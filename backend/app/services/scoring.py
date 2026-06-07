from app.utils.character_rules import classify_character

AXES = ["depth", "solo", "theory", "explore"]

# 신뢰도 기반 적응형 파라미터
MIN_DETAIL = 3       # 불확실 축 최소 질문 수 (홀수 → 동점 없이 깔끔한 H/L)
MAX_DETAIL = 5       # 불확실 축 최대 질문 수 (너무 길어짐 방지)


def _lean(answers: list[str]) -> int:
    """심화 답변들의 방향 점수. a=-1(Low), b=+1(High)"""
    return sum(1 if x == "b" else -1 for x in answers)


def pick_next_detail(gateway: dict, detail: dict):
    """
    다음에 물어볼 심화 질문 (axis, seq) 반환. 없으면 None(=종료).

    CAT(적응형) 종료 규칙:
      - 게이트웨이 'b'(불확실) 축만 대상
      - 최소 MIN_DETAIL개는 묻는다 (홀수라 동점 없음)
      - 그 다음부터는 '남은 질문으로 결과를 못 뒤집을 만큼' 기울면 종료
        (asked=3 → |lean|>2, asked=4 → |lean|>1)
      - MAX_DETAIL개 도달하면 무조건 종료
    """
    for axis in AXES:
        if gateway.get(axis) != "b":
            continue
        answers = detail.get(axis, [])
        asked = len(answers)
        remaining = MAX_DETAIL - asked

        if asked >= MAX_DETAIL:
            continue  # 최대치
        if asked >= MIN_DETAIL and abs(_lean(answers)) > remaining:
            continue  # 남은 질문으로 못 뒤집음 → 확정

        return (axis, asked + 1)

    return None  # 모든 불확실 축 해소 → 종료


def compute_adaptive_scores(gateway: dict, detail: dict) -> dict:
    """
    gateway: {axis: "a"/"b"/"c"}
    detail:  {axis: ["a","b",...]}

    반환: {depth, solo, theory, explore} 각 0~10

    점수 체계:
      gateway a → 2.0 (확실한 Low)
      gateway c → 8.0 (확실한 High)
      gateway b → base 5.0 + 심화답변(a:-2, b:+2) 누적, [0,10] 클램프
    """
    scores = {}
    for axis in AXES:
        gw = gateway.get(axis, "b")
        if gw == "a":
            scores[axis] = 2.0
        elif gw == "c":
            scores[axis] = 8.0
        else:
            base = 5.0
            adj = sum(-2 if x == "a" else 2 for x in detail.get(axis, []))
            scores[axis] = max(0.0, min(10.0, base + adj))
    return {k: round(v, 1) for k, v in scores.items()}


def get_character(gateway: dict, detail: dict) -> tuple[str, str, dict]:
    scores = compute_adaptive_scores(gateway, detail)
    char_id, char_name = classify_character(scores)
    return char_id, char_name, scores
