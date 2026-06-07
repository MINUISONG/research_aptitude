CHARACTER_MAP = {
    (True,  False, True,  True):  "C1",  # 새벽 3시 유레카형
    (True,  False, False, True):  "C2",  # 일단 GPU 돌려봐형
    (True,  False, True,  False): "C3",  # 논문 하나만 더 읽을게형
    (False, False, True,  True):  "C4",  # 아 그거 내가 3년 전에형
    (False, False, False, True):  "C5",  # 마감 전날 각성형
    (False, True,  False, True):  "C6",  # 6개 프로젝트 동시진행형
    (True,  True,  True,  False): "C7",  # 레퍼런스 오타 못 참는형
    (False, True,  False, False): "C8",  # 새벽 연구실 스토리 올리는형
    # 비확정 패턴 → 근접 캐릭터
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

THRESHOLD = 5  # 0~10 점 기준 (적응형 설문)

def classify_character(scores: dict) -> tuple[str, str]:
    pattern = (
        scores["depth"]   >= THRESHOLD,
        scores["solo"]    >= THRESHOLD,
        scores["theory"]  >= THRESHOLD,
        scores["explore"] >= THRESHOLD,
    )
    char_id = CHARACTER_MAP[pattern]
    return char_id, CHARACTER_NAMES[char_id]
