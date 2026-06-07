"""
CLOVA Studio API (HyperCLOVA X) — 개인화 리포트 생성.
실패/타임아웃 시 None 반환 → report 단계에서 캐릭터 고정 텍스트로 폴백.
"""
import uuid
import httpx
from app.config import settings

AXIS_KO = {"depth": "깊이", "solo": "단독", "theory": "이론", "explore": "탐험"}


def _headers() -> dict:
    return {
        "Authorization": f"Bearer {settings.CLOVA_API_KEY}",
        "X-NCP-CLOVASTUDIO-REQUEST-ID": str(uuid.uuid4()),
        "Content-Type": "application/json",
    }


async def generate_report(character_name: str, scores: dict, certainty: float) -> str | None:
    """4축 점수 + 캐릭터로 200자 내외 개인화 리포트 생성"""
    score_txt = ", ".join(f"{AXIS_KO[k]} {v}/10" for k, v in scores.items())
    prompt = (
        f"당신은 연구자 성향 분석 전문가입니다. "
        f"아래 사람의 연구 스타일을 따뜻하지만 통찰력 있게 분석해 주세요.\n\n"
        f"유형: {character_name}\n"
        f"4축 점수: {score_txt}\n"
        f"분류 확신도: {round(certainty*100)}%\n\n"
        f"조건: 200자 이내, 한 문단, 존댓말, '당신은'으로 시작. "
        f"점수의 의미를 엮어 이 사람만의 강점과 다음 한 걸음을 제시하세요. "
        f"이모지·목록·따옴표 없이 자연스러운 산문으로."
    )
    payload = {
        "messages": [
            {"role": "system", "content": "당신은 간결하고 통찰력 있는 연구 멘토입니다."},
            {"role": "user", "content": prompt},
        ],
        "maxTokens": 320,
        "temperature": 0.7,
        "topP": 0.8,
        "repeatPenalty": 1.2,
    }
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            r = await client.post(settings.CLOVA_API_URL, json=payload, headers=_headers())
        if r.status_code != 200:
            return None
        content = (
            r.json().get("result", {}).get("message", {}).get("content", "") or ""
        ).strip()
        return content or None
    except Exception:
        return None
