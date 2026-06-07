"""
문제 시드 스크립트 — 게이트웨이 4개 + 심화 12개 총 16개
실행: python scripts/seed_questions.py
"""
import asyncio, asyncpg, os
from dotenv import load_dotenv

load_dotenv()

QUESTIONS = [
    # ── 게이트웨이 (phase=gateway, 3지선다) ──────────────────────────────
    {
        "axis": "depth", "phase": "gateway", "seq": 1,
        "text": "논문 읽다 막혔다. 당신의 선택은?",
        "option_a": "일단 넘어가고 전체 흐름을 먼저 파악한다",
        "tag_a": "넓게 탐색",
        "option_b": "중요하면 파고들고 급하면 넘어간다 — 상황에 따라 다르다",
        "tag_b": "상황에 따라",
        "option_c": "이해될 때까지 그 부분만 계속 파고든다",
        "tag_c": "깊게 파고들기",
    },
    {
        "axis": "solo", "phase": "gateway", "seq": 2,
        "text": "아이디어가 가장 잘 나오는 순간은?",
        "option_a": "동료들과 열띤 토론을 할 때",
        "tag_a": "협업 지향",
        "option_b": "혼자여도 같이여도 된다 — 내용이 더 중요하다",
        "tag_b": "상황에 따라",
        "option_c": "혼자 조용히 몰입할 때",
        "tag_c": "단독 작업",
    },
    {
        "axis": "theory", "phase": "gateway", "seq": 3,
        "text": "실험 결과가 이론과 다를 때?",
        "option_a": "결과가 좋으면 이론 설명은 나중에도 된다",
        "tag_a": "실용·적용",
        "option_b": "더 실험해보고 패턴이 보이면 이론을 찾는다",
        "tag_b": "상황에 따라",
        "option_c": "이론적으로 설명되지 않으면 결과를 믿을 수 없다",
        "tag_c": "이론·원리",
    },
    {
        "axis": "explore", "phase": "gateway", "seq": 4,
        "text": "더 흥미롭지만 불확실한 새 주제 제안. 기존 주제는 80% 완성.",
        "option_a": "기존 주제를 끝낸다. 완성이 우선이다",
        "tag_a": "안정 추구",
        "option_b": "새 주제를 탐색해보되 기존 것도 병행한다",
        "tag_b": "상황에 따라",
        "option_c": "바로 새 주제로 뛰어든다. 흥미가 더 중요하다",
        "tag_c": "탐험·새로움",
    },

    # ── 심화: depth (phase=detail) ────────────────────────────────────────
    {
        "axis": "depth", "phase": "detail", "seq": 1,
        "text": "새로운 AI 기법을 처음 접할 때 자연스러운 행동은?",
        "option_a": "일단 써보고 나중에 원리를 파악한다",
        "tag_a": "넓게 탐색",
        "option_b": "어떻게 작동하는지 원리부터 이해한다",
        "tag_b": "깊게 파고들기",
        "option_c": None, "tag_c": None,
    },
    {
        "axis": "depth", "phase": "detail", "seq": 2,
        "text": "연구 범위를 정할 때 당신의 경향은?",
        "option_a": "여러 문제를 넓고 가볍게 탐색하는 편이다",
        "tag_a": "넓게 탐색",
        "option_b": "하나의 문제를 좁고 깊게 파는 편이다",
        "tag_b": "깊게 파고들기",
        "option_c": None, "tag_c": None,
    },
    {
        "axis": "depth", "phase": "detail", "seq": 3,
        "text": "다른 팀의 발표를 들을 때 집중하게 되는 것은?",
        "option_a": "전체적인 흐름과 아이디어",
        "tag_a": "넓게 탐색",
        "option_b": "방법론과 세부 구현 방식",
        "tag_b": "깊게 파고들기",
        "option_c": None, "tag_c": None,
    },
    {
        "axis": "depth", "phase": "detail", "seq": 4,
        "text": "관심 분야의 새 논문이 쏟아진다. 당신은?",
        "option_a": "제목·초록만 빠르게 훑어 흐름을 잡는다",
        "tag_a": "넓게 탐색",
        "option_b": "핵심 논문 한 편을 끝까지 정독한다",
        "tag_b": "깊게 파고들기",
        "option_c": None, "tag_c": None,
    },
    {
        "axis": "depth", "phase": "detail", "seq": 5,
        "text": "스터디에서 한 주제를 맡았다. 어떻게 준비하나?",
        "option_a": "여러 소주제를 폭넓게 정리해 발표한다",
        "tag_a": "넓게 탐색",
        "option_b": "한 소주제를 끝까지 파서 깊게 발표한다",
        "tag_b": "깊게 파고들기",
        "option_c": None, "tag_c": None,
    },

    # ── 심화: solo ────────────────────────────────────────────────────────
    {
        "axis": "solo", "phase": "detail", "seq": 1,
        "text": "막히는 문제가 있을 때 먼저 하는 행동은?",
        "option_a": "동료나 교수에게 바로 물어본다",
        "tag_a": "협업 지향",
        "option_b": "혼자 충분히 고민한 뒤 도움을 구한다",
        "tag_b": "단독 작업",
        "option_c": None, "tag_c": None,
    },
    {
        "axis": "solo", "phase": "detail", "seq": 2,
        "text": "선호하는 작업 공간은?",
        "option_a": "활기찬 카페나 열린 공간, 자극이 있어도 된다",
        "tag_a": "협업 지향",
        "option_b": "조용한 공간, 방해받지 않는 환경이 필수다",
        "tag_b": "단독 작업",
        "option_c": None, "tag_c": None,
    },
    {
        "axis": "solo", "phase": "detail", "seq": 3,
        "text": "공동 vs 단독 프로젝트 선택권이 있다면?",
        "option_a": "공동 — 서로 자극이 되고 빈틈을 채울 수 있다",
        "tag_a": "협업 지향",
        "option_b": "단독 — 내 방식대로 내 속도로 할 수 있다",
        "tag_b": "단독 작업",
        "option_c": None, "tag_c": None,
    },
    {
        "axis": "solo", "phase": "detail", "seq": 4,
        "text": "좋은 결과가 나왔다. 먼저 드는 생각은?",
        "option_a": "빨리 팀과 공유하고 피드백 받고 싶다",
        "tag_a": "협업 지향",
        "option_b": "혼자 더 다듬은 뒤에 보여주고 싶다",
        "tag_b": "단독 작업",
        "option_c": None, "tag_c": None,
    },
    {
        "axis": "solo", "phase": "detail", "seq": 5,
        "text": "긴 연구 기간을 함께할 방식을 고른다면?",
        "option_a": "여럿이 자주 만나며 함께 가는 방식",
        "tag_a": "협업 지향",
        "option_b": "각자 맡아 독립적으로 가는 방식",
        "tag_b": "단독 작업",
        "option_c": None, "tag_c": None,
    },

    # ── 심화: theory ──────────────────────────────────────────────────────
    {
        "axis": "theory", "phase": "detail", "seq": 1,
        "text": "논문에서 가장 먼저 집중해서 읽는 섹션은?",
        "option_a": "결과 수치와 실험 설계",
        "tag_a": "실용·적용",
        "option_b": "배경 이론과 방법론의 근거",
        "tag_b": "이론·원리",
        "option_c": None, "tag_c": None,
    },
    {
        "axis": "theory", "phase": "detail", "seq": 2,
        "text": "연구 아이디어의 출발점은 주로 어디인가?",
        "option_a": '"이걸 실제로 만들면?" 이라는 문제 의식',
        "tag_a": "실용·적용",
        "option_b": '"이 이론이 맞다면 이런 현상이 있어야 한다" 라는 가설',
        "tag_b": "이론·원리",
        "option_c": None, "tag_c": None,
    },
    {
        "axis": "theory", "phase": "detail", "seq": 3,
        "text": "새 기술을 배울 때 선호하는 방식은?",
        "option_a": "직접 코딩하거나 실험하면서 몸으로 익힌다",
        "tag_a": "실용·적용",
        "option_b": "개념과 원리를 충분히 이해한 뒤 적용한다",
        "tag_b": "이론·원리",
        "option_c": None, "tag_c": None,
    },
    {
        "axis": "theory", "phase": "detail", "seq": 4,
        "text": "성능이 아주 좋은 새 모델을 봤다. 당신의 반응은?",
        "option_a": "일단 내 문제에 적용해본다",
        "tag_a": "실용·적용",
        "option_b": "왜 잘 되는지 구조부터 뜯어본다",
        "tag_b": "이론·원리",
        "option_c": None, "tag_c": None,
    },
    {
        "axis": "theory", "phase": "detail", "seq": 5,
        "text": "연구의 가치를 평가하는 당신의 기준은?",
        "option_a": "실제로 쓸모 있는가가 가장 중요하다",
        "tag_a": "실용·적용",
        "option_b": "원리적으로 새로운가가 가장 중요하다",
        "tag_b": "이론·원리",
        "option_c": None, "tag_c": None,
    },

    # ── 심화: explore ─────────────────────────────────────────────────────
    {
        "axis": "explore", "phase": "detail", "seq": 1,
        "text": "마감 일주일 전, 더 좋은 접근법을 발견했다면?",
        "option_a": "기존 방법으로 마무리한다. 완성이 먼저다",
        "tag_a": "안정 추구",
        "option_b": "남은 시간에 새 방법을 시도해본다",
        "tag_b": "탐험·새로움",
        "option_c": None, "tag_c": None,
    },
    {
        "axis": "explore", "phase": "detail", "seq": 2,
        "text": "연구에서 '실패'를 어떻게 바라보는가?",
        "option_a": "피해야 한다. 검증된 방법으로 리스크를 줄인다",
        "tag_a": "안정 추구",
        "option_b": "탐험의 부산물. 실패도 배움이다",
        "tag_b": "탐험·새로움",
        "option_c": None, "tag_c": None,
    },
    {
        "axis": "explore", "phase": "detail", "seq": 3,
        "text": "여러 가능성을 동시에 탐색하는 것은?",
        "option_a": "집중력이 분산된다. 하나에 집중하는 편이다",
        "tag_a": "안정 추구",
        "option_b": "자연스럽다. 여러 방향을 동시에 보는 것이 좋다",
        "tag_b": "탐험·새로움",
        "option_c": None, "tag_c": None,
    },
    {
        "axis": "explore", "phase": "detail", "seq": 4,
        "text": "두 주제 중 하나를 골라야 한다면?",
        "option_a": "성공이 거의 보장된 안전한 주제",
        "tag_a": "안정 추구",
        "option_b": "실패 가능성 크지만 새로운 주제",
        "tag_b": "탐험·새로움",
        "option_c": None, "tag_c": None,
    },
    {
        "axis": "explore", "phase": "detail", "seq": 5,
        "text": "연구 도중 예상 밖 현상을 발견했다. 당신은?",
        "option_a": "원래 계획을 지켜 마무리에 집중한다",
        "tag_a": "안정 추구",
        "option_b": "계획을 틀어서라도 그 현상을 파보고 싶다",
        "tag_b": "탐험·새로움",
        "option_c": None, "tag_c": None,
    },
]


async def main():
    url = os.getenv("DATABASE_URL").replace("+asyncpg", "")
    conn = await asyncpg.connect(url)
    try:
        await conn.execute("DELETE FROM questions")
        await conn.executemany(
            """INSERT INTO questions
               (axis, phase, seq, text, option_a, tag_a, option_b, tag_b, option_c, tag_c)
               VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10)""",
            [(q["axis"], q["phase"], q["seq"], q["text"],
              q["option_a"], q["tag_a"], q["option_b"], q["tag_b"],
              q.get("option_c"), q.get("tag_c")) for q in QUESTIONS],
        )
        count = await conn.fetchval("SELECT COUNT(*) FROM questions")
        print(f"Seeded {count} questions OK")
    finally:
        await conn.close()

asyncio.run(main())
