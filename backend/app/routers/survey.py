import uuid
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.question import Question
from app.models.session import SurveySession
from app.services.scoring import compute_adaptive_scores
from app.services.bayesian import (
    pick_next_question, classify, compute_belief, top_character, THRESHOLD,
)
from app.services.clova import generate_report
from app.utils.character_rules import CHARACTER_NAMES

router = APIRouter()


# ── 1. 게이트웨이 질문 반환 ──────────────────────────────────────────────
@router.get("/start")
async def get_gateway_questions(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Question)
        .where(Question.phase == "gateway")
        .order_by(Question.seq)
    )
    questions = result.scalars().all()
    return {
        "phase": "gateway",
        "questions": [
            {
                "id": q.id, "axis": q.axis, "text": q.text,
                "option_a": q.option_a, "tag_a": q.tag_a,
                "option_b": q.option_b, "tag_b": q.tag_b,
                "option_c": q.option_c, "tag_c": q.tag_c,
            }
            for q in questions
        ],
    }


# ── 2. 다음 질문 1개 반환 (베이지안 적응형) ──────────────────────────────
class AdaptiveState(BaseModel):
    gateway: dict[str, str]            # {axis: "a"/"b"/"c"}
    detail: dict[str, list[str]] = {}  # {axis: ["a","b",...]}

@router.post("/next")
async def get_next_question(payload: AdaptiveState, db: AsyncSession = Depends(get_db)):
    belief = compute_belief(payload.gateway, payload.detail)
    top_c, top_p = top_character(belief)
    nxt = pick_next_question(payload.gateway, payload.detail)

    # 진행 바용 확신도(0~1): 임계값 도달 정도
    certainty = min(1.0, top_p / THRESHOLD)

    if nxt is None:
        return {
            "phase": "complete", "question": None,
            "top": {"id": top_c, "prob": round(top_p, 4)},
            "certainty": round(certainty, 3),
        }

    axis, seq = nxt
    result = await db.execute(
        select(Question)
        .where(Question.phase == "detail", Question.axis == axis, Question.seq == seq)
        .limit(1)
    )
    q = result.scalar_one_or_none()
    if q is None:
        return {"phase": "complete", "question": None,
                "top": {"id": top_c, "prob": round(top_p, 4)},
                "certainty": round(certainty, 3)}

    return {
        "phase": "detail", "axis": axis,
        "top": {"id": top_c, "prob": round(top_p, 4)},
        "certainty": round(certainty, 3),
        "question": {
            "id": q.id, "axis": q.axis, "text": q.text,
            "option_a": q.option_a, "tag_a": q.tag_a,
            "option_b": q.option_b, "tag_b": q.tag_b,
        },
    }


# ── 3. 최종 제출 ─────────────────────────────────────────────────────────
class SurveySubmit(BaseModel):
    gateway: dict[str, str]
    detail: dict[str, list[str]] = {}

@router.post("/submit")
async def submit_survey(payload: SurveySubmit, db: AsyncSession = Depends(get_db)):
    if len(payload.gateway) != 4:
        raise HTTPException(status_code=422, detail="게이트웨이 4개 축을 모두 답해야 합니다.")

    primary, certainty, dist = classify(payload.gateway, payload.detail)
    scores = compute_adaptive_scores(payload.gateway, payload.detail)
    char_name = CHARACTER_NAMES.get(primary, "")

    # CLOVA 개인화 리포트 생성 (실패 시 None → report 단계에서 폴백)
    clova_report = await generate_report(char_name, scores, certainty)

    session = SurveySession(
        id=str(uuid.uuid4()),
        session_token=str(uuid.uuid4()),
        character_id=primary,
        answers={
            "gateway": payload.gateway,
            "detail": payload.detail,
            "distribution": dist,            # 8개 캐릭터 확률 분포
            "certainty": round(certainty, 4),
        },
        scores=scores,
        clova_report=clova_report,
        status="done",
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)

    return {
        "session_token": session.session_token,
        "character_id": primary,
        "character_name": CHARACTER_NAMES.get(primary, ""),
        "certainty": round(certainty, 4),
        "scores": scores,
    }
