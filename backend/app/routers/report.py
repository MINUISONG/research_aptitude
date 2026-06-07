from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.session import SurveySession
from app.services.characters import get_character_data, get_character_fields
from app.utils.character_rules import CHARACTER_NAMES

router = APIRouter()

# 축 순서 → 레이더 차트 라벨 매핑
AXIS_LABELS = ["깊이 탐구", "단독 작업", "이론 중심", "안정 추구"]
AXIS_KEYS = ["depth", "solo", "theory", "explore"]


@router.get("/{session_token}")
async def get_result(session_token: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(SurveySession).where(SurveySession.session_token == session_token)
    )
    session = result.scalar_one_or_none()
    if session is None:
        raise HTTPException(status_code=404, detail="결과를 찾을 수 없습니다.")

    char = get_character_data(session.character_id)
    scores = session.scores  # {depth, solo, theory, explore}
    answers = session.answers or {}

    # 공감 포인트: CLOVA 생성값 우선, 없으면 캐릭터 고정 empathy
    empathy = session.clova_empathy or char.get("empathy", "")
    growth = session.clova_growth or char.get("growth", "")
    report = session.clova_report or char.get("fallback_report", "")

    # AI 분야 Top3: pgvector 결과 우선, 없으면 캐릭터별 큐레이션 폴백
    fields = session.top3_fields or get_character_fields(session.character_id)

    # 베이지안 확률 분포 (이름 붙여서 상위 3개)
    raw_dist = answers.get("distribution", [])
    distribution = [
        {"id": d["id"], "name": CHARACTER_NAMES.get(d["id"], ""),
         "prob": round(d["prob"] * 100, 1)}
        for d in raw_dist
    ]
    certainty = round(answers.get("certainty", 0) * 100, 1)

    return {
        "session_token": session_token,
        "status": session.status,
        "badge": f"확신도 {certainty:g}%",
        "character_id": session.character_id,
        "character_name": CHARACTER_NAMES.get(session.character_id, ""),
        "image": char.get("image", ""),
        "empathy": empathy,
        "superpower": char.get("superpower", ""),
        "axes": AXIS_LABELS,
        "scores": [scores.get(k, 0) for k in AXIS_KEYS],
        "pros": char.get("pros", []),
        "cons": char.get("cons", []),
        "growth": growth,
        "growth_why": char.get("growth_why", ""),
        "professors": [
            {"rank": f"{i+1}순위", "name": p["name"], "desc": p["desc"]}
            for i, p in enumerate(char.get("professors", []))
        ],
        "fields": fields,
        "report": report,
        "distribution": distribution,   # [{id, name, prob%}] 내림차순
        "certainty": certainty,         # 1위 확률 %
    }
