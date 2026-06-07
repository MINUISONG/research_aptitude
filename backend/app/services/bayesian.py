"""
베이지안 적응형 분류 엔진.
8개 캐릭터에 대한 확률 분포를 들고, 답변마다 갱신하며,
정보이득이 가장 큰 질문을 골라 던지고, 확신(임계값)에 도달하면 종료.
CPU 산수만 사용 (후보 8개 × 4축).
"""
import math

# 캐릭터별 4축 패턴: True=High, False=Low  (depth, solo, theory, explore)
CHAR_PATTERNS = {
    "C1": (True,  False, True,  True),   # 새벽 3시 유레카형
    "C2": (True,  False, False, True),   # 일단 GPU 돌려봐형
    "C3": (True,  False, True,  False),  # 논문 하나만 더 읽을게형
    "C4": (False, False, True,  True),   # 아 그거 내가 3년 전에형
    "C5": (False, False, False, True),   # 마감 전날 각성형
    "C6": (False, True,  False, True),   # 6개 프로젝트 동시진행형
    "C7": (True,  True,  True,  False),  # 레퍼런스 오타 못 참는형
    "C8": (False, True,  False, False),  # 새벽 연구실 스토리 올리는형
}
AXES = ["depth", "solo", "theory", "explore"]
AXIS_IDX = {a: i for i, a in enumerate(AXES)}

# 적응형 파라미터
P_STRENGTH = 0.8       # 답변 신뢰 강도 (High축인 사람이 High답할 확률)
MIN_DETAIL = 3         # 심화 최소 질문 수 (무조건)
MAX_DETAIL = 12        # 심화 최대 (안전 상한)
THRESHOLD = 0.60       # top 확률이 이 값 넘으면 종료
DETAIL_PER_AXIS = 5    # 축당 보유 심화 질문 수


def uniform_belief() -> dict:
    return {c: 1.0 / len(CHAR_PATTERNS) for c in CHAR_PATTERNS}


def _p_answer_high(char: str, axis: str) -> float:
    """캐릭터가 이 축 질문에 High쪽을 고를 확률"""
    is_high = CHAR_PATTERNS[char][AXIS_IDX[axis]]
    return P_STRENGTH if is_high else (1.0 - P_STRENGTH)


def _update(belief: dict, axis: str, direction: str) -> dict:
    """direction: 'high' | 'low' | 'neutral'(증거없음)"""
    if direction == "neutral":
        return dict(belief)
    nb = {}
    for c in belief:
        ph = _p_answer_high(c, axis)
        lik = ph if direction == "high" else (1.0 - ph)
        nb[c] = belief[c] * lik
    s = sum(nb.values()) or 1.0
    return {c: v / s for c, v in nb.items()}


def _entropy(belief: dict) -> float:
    return -sum(p * math.log2(p) for p in belief.values() if p > 0)


def top_character(belief: dict) -> tuple[str, float]:
    c = max(belief, key=lambda k: belief[k])
    return c, belief[c]


def compute_belief(gateway: dict, detail: dict) -> dict:
    """전체 답변으로 확률 분포 재계산 (stateless)"""
    b = uniform_belief()
    for axis, ans in gateway.items():
        direction = {"a": "low", "c": "high", "b": "neutral"}.get(ans, "neutral")
        b = _update(b, axis, direction)
    for axis, answers in detail.items():
        for ans in answers:
            b = _update(b, axis, "high" if ans == "b" else "low")
    return b


def _expected_info_gain(belief: dict, axis: str) -> float:
    """이 축 질문을 던졌을 때 기대 엔트로피 감소량"""
    h0 = _entropy(belief)
    p_high = sum(belief[c] * _p_answer_high(c, axis) for c in belief)
    p_low = 1.0 - p_high
    h_high = _entropy(_update(belief, axis, "high"))
    h_low = _entropy(_update(belief, axis, "low"))
    return h0 - (p_high * h_high + p_low * h_low)


def pick_next_question(gateway: dict, detail: dict):
    """
    다음 심화 질문 (axis, seq) 반환. 종료면 None.
    종료 조건:
      - 심화 MAX_DETAIL 도달, 또는
      - 심화 MIN_DETAIL 이상 AND top 확률 >= THRESHOLD
    질문 선택: 남은 질문이 있는 축 중 정보이득 최대.
    """
    belief = compute_belief(gateway, detail)
    dc = sum(len(v) for v in detail.values())
    _, top_p = top_character(belief)

    if dc >= MAX_DETAIL:
        return None
    if dc >= MIN_DETAIL and top_p >= THRESHOLD:
        return None

    candidates = []
    for axis in AXES:
        asked = len(detail.get(axis, []))
        if asked < DETAIL_PER_AXIS:
            ig = _expected_info_gain(belief, axis)
            candidates.append((ig, axis, asked + 1))
    if not candidates:
        return None

    candidates.sort(key=lambda x: x[0], reverse=True)
    _, axis, seq = candidates[0]
    return (axis, seq)


def classify(gateway: dict, detail: dict) -> tuple[str, float, list]:
    """
    반환: (primary_char_id, certainty, distribution)
      distribution: [{"id": "C1", "prob": 0.42}, ...] 확률 내림차순
    """
    belief = compute_belief(gateway, detail)
    dist = sorted(
        ({"id": c, "prob": round(p, 4)} for c, p in belief.items()),
        key=lambda d: d["prob"], reverse=True,
    )
    primary = dist[0]["id"]
    certainty = dist[0]["prob"]
    return primary, certainty, dist
