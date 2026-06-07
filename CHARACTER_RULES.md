# CHARACTER_RULES.md — 캐릭터 분류 룰 테이블

4축 H/L 패턴 → 8캐릭터 매핑 (확정, 변경 금지)

## 축 정의
- **depth**: depth_breadth — H=깊이 파기, L=넓게 탐색
- **solo**: solo_collab — H=협업 지향, L=단독 작업
- **theory**: theory_practice — H=이론 중심, L=실용 중심
- **explore**: stability_exploration — H=탐험·새로움, L=안정·완성

기준값: 각 축 5문항 × 5점 = 25점 만점 → 13점 이상 = H, 12점 이하 = L

---

## 확정 매핑 테이블 (8개 고유 패턴)

| depth | solo | theory | explore | 캐릭터 ID | 캐릭터명 |
|-------|------|--------|---------|----------|---------|
| H | L | H | H | C1 | 새벽 3시 유레카형 |
| H | L | L | H | C2 | 일단 GPU 돌려봐형 |
| H | L | H | L | C3 | 논문 하나만 더 읽을게형 |
| L | L | H | H | C4 | 아 그거 내가 3년 전에형 |
| L | L | L | H | C5 | 마감 전날 각성형 |
| L | H | L | H | C6 | 6개 프로젝트 동시진행형 |
| H | H | H | L | C7 | 레퍼런스 오타 못 참는형 |
| L | H | L | L | C8 | 새벽 연구실 스토리 올리는형 |

---

## 비확정 패턴 → 근접 캐릭터 매핑

| depth | solo | theory | explore | 매핑 캐릭터 | 이유 |
|-------|------|--------|---------|-----------|------|
| H | H | H | H | C7 (레퍼런스오타) | theory+depth+solo(협업) 조합 |
| H | H | L | H | C6 (6개동시진행) | solo(협업)+explore 우선 |
| H | H | L | L | C8 (스토리올리는) | solo(협업)+L theory 우선 |
| H | L | L | L | C3 (논문하나더) | depth+solo(단독) 유사 |
| L | H | H | H | C6 (6개동시진행) | solo(협업)+explore 우선 |
| L | H | H | L | C7 (레퍼런스오타) | theory+solo(협업) 유사 |
| L | L | H | L | C3 (논문하나더) | theory 우선 |
| L | L | L | L | C8 (스토리올리는) | 모든 축 낮음 |

---

## Python 구현 코드

```python
# app/utils/character_rules.py

CHARACTER_MAP = {
    # (depth, solo, theory, explore) — H=True, L=False
    (True,  False, True,  True):  "C1",  # 새벽 3시 유레카형
    (True,  False, False, True):  "C2",  # 일단 GPU 돌려봐형
    (True,  False, True,  False): "C3",  # 논문 하나만 더 읽을게형
    (False, False, True,  True):  "C4",  # 아 그거 내가 3년 전에형
    (False, False, False, True):  "C5",  # 마감 전날 각성형
    (False, True,  False, True):  "C6",  # 6개 프로젝트 동시진행형
    (True,  True,  True,  False): "C7",  # 레퍼런스 오타 못 참는형
    (False, True,  False, False): "C8",  # 새벽 연구실 스토리 올리는형
    # 비확정 패턴
    (True,  True,  True,  True):  "C7",
    (True,  True,  False, True):  "C6",
    (True,  True,  False, False): "C8",
    (True,  False, False, False): "C3",
    (False, True,  True,  True):  "C6",
    (False, True,  True,  False): "C7",
    (False, False, True,  False): "C3",
    (False, False, False, False): "C8",
}

CHARACTER_NAMES = {
    "C1": "새벽 3시 유레카형",
    "C2": "일단 GPU 돌려봐형",
    "C3": "논문 하나만 더 읽을게형",
    "C4": "아 그거 내가 3년 전에형",
    "C5": "마감 전날 각성형",
    "C6": "6개 프로젝트 동시진행형",
    "C7": "레퍼런스 오타 못 참는형",
    "C8": "새벽 연구실 스토리 올리는형",
}

THRESHOLD = 13  # 25점 만점 기준 중앙값

def classify_character(scores: dict) -> tuple[str, str]:
    """
    scores = {"depth": 18, "solo": 10, "theory": 20, "explore": 7}
    returns (character_id, character_name)
    """
    pattern = (
        scores["depth"]  >= THRESHOLD,
        scores["solo"]   >= THRESHOLD,
        scores["theory"] >= THRESHOLD,
        scores["explore"] >= THRESHOLD,
    )
    char_id = CHARACTER_MAP[pattern]
    return char_id, CHARACTER_NAMES[char_id]
```

---

## 점수 계산 방식

```
각 축당 5문항 × 5점 = 25점 만점
A 선택 = 낮은 점수 방향 (1점)
B 선택 = 높은 점수 방향 (5점)
중간 선택지 = 2, 3, 4점

depth 축:  Q1~Q5  합산
solo 축:   Q6~Q10 합산
theory 축: Q11~Q15 합산
explore 축: Q16~Q20 합산

보완 문항 Q21~Q23은 해당 축 점수에 가중치 1.0으로 추가 반영
```
