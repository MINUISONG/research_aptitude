"""
베이지안 적응형 설문 검증
실행: python scripts/test_adaptive.py  (서버 실행 중이어야 함)
"""
import httpx

BASE = "http://localhost:8000"


def run_survey(gateway, strategy):
    """gateway + 심화전략으로 시뮬레이션. (총질문수, 심화수, 마지막certainty, submit) 반환"""
    detail = {}
    dc = 0
    last_certainty = 0.0
    while True:
        r = httpx.post(f"{BASE}/api/survey/next",
                       json={"gateway": gateway, "detail": detail}, timeout=10.0).json()
        last_certainty = r.get("certainty", 0)
        if r["phase"] == "complete":
            break
        axis = r["question"]["axis"]
        ans = strategy(axis, len(detail.get(axis, [])))
        detail.setdefault(axis, []).append(ans)
        dc += 1
    sub = httpx.post(f"{BASE}/api/survey/submit",
                     json={"gateway": gateway, "detail": detail}, timeout=10.0).json()
    res = httpx.get(f"{BASE}/api/report/{sub['session_token']}", timeout=10.0).json()
    return 4 + dc, dc, last_certainty, sub, res


print("=" * 62)
print("[1] 일관 답변 (모든 축 B → 심화 전부 b)")
gw = {"depth": "b", "solo": "b", "theory": "b", "explore": "b"}
total, dc, cert, sub, res = run_survey(gw, lambda ax, n: "b")
print(f"  총 {total}문항 (심화 {dc}), 최종확신 {cert}")
print(f"  → {sub['character_name']} (확신도 {sub['certainty']*100:.0f}%)")
print(f"  분포 상위3: " + ", ".join(
    f"{d['name']} {d['prob']}%" for d in res['distribution'][:3]))

print("=" * 62)
print("[2] 애매한 답변 (모든 축 B → 번갈아 a,b,a,b,a)")
total, dc, cert, sub, res = run_survey(gw, lambda ax, n: "a" if n % 2 == 0 else "b")
print(f"  총 {total}문항 (심화 {dc})")
print(f"  → {sub['character_name']} (확신도 {sub['certainty']*100:.0f}%)")
print(f"  분포 상위3: " + ", ".join(
    f"{d['name']} {d['prob']}%" for d in res['distribution'][:3]))

print("=" * 62)
print("[3] 확실한 게이트웨이 (전부 A/C) → 심화 최소 3개만")
gw2 = {"depth": "c", "solo": "a", "theory": "c", "explore": "a"}
total, dc, cert, sub, res = run_survey(gw2, lambda ax, n: "b")
print(f"  총 {total}문항 (심화 {dc})")
print(f"  → {sub['character_name']} (확신도 {sub['certainty']*100:.0f}%)")
print(f"  분포 상위3: " + ", ".join(
    f"{d['name']} {d['prob']}%" for d in res['distribution'][:3]))

print("=" * 62)
print("[4] 8개 캐릭터 도달성 (게이트웨이 + 심화 모두 패턴과 일관)")
# axis 순서: depth, solo, theory, explore.  True=High(c/b), False=Low(a/a)
patterns = {
    "C1": (True,  False, True,  True),
    "C2": (True,  False, False, True),
    "C3": (True,  False, True,  False),
    "C4": (False, False, True,  True),
    "C5": (False, False, False, True),
    "C6": (False, True,  False, True),
    "C7": (True,  True,  True,  False),
    "C8": (False, True,  False, False),
}
AX = ["depth", "solo", "theory", "explore"]
got = set()
for expect, pat in patterns.items():
    pdict = dict(zip(AX, pat))
    # 게이트웨이: High=c, Low=a (확실하게)
    gw3 = {ax: ("c" if pdict[ax] else "a") for ax in AX}
    # 심화: 그 축이 High면 b, Low면 a (일관)
    strat = lambda ax, n, pd=pdict: "b" if pd[ax] else "a"
    _, _, _, sub, _ = run_survey(gw3, strat)
    cid = sub["character_id"]
    mark = "OK" if cid == expect else f"-> {cid}"
    print(f"  {expect}: {sub['character_name']} ({sub['certainty']*100:.0f}%) [{mark}]")
    got.add(cid)
print(f"\n  도달: {len(got)}/8")
