"""전체 플로우 1회 + 결과(분포/분야/CLOVA리포트) 검증"""
import httpx

BASE = "http://localhost:8000"

# 게이트웨이: 확실한 깊이H/단독L/이론H/탐험H → C1
gw = {"depth": "c", "solo": "a", "theory": "c", "explore": "c"}
detail = {}
while True:
    r = httpx.post(f"{BASE}/api/survey/next",
                   json={"gateway": gw, "detail": detail}, timeout=15).json()
    if r["phase"] == "complete":
        break
    ax = r["question"]["axis"]
    detail.setdefault(ax, []).append("b")

print("심화 질문 수:", sum(len(v) for v in detail.values()))
sub = httpx.post(f"{BASE}/api/survey/submit",
                 json={"gateway": gw, "detail": detail}, timeout=40).json()
print("제출:", sub["character_name"], "확신도", f"{sub['certainty']*100:.0f}%")

res = httpx.get(f"{BASE}/api/report/{sub['session_token']}", timeout=15).json()
print("\n--- 결과 검증 ---")
print("badge       :", res["badge"])
print("certainty   :", res["certainty"], "%")
print("분포 개수   :", len(res["distribution"]), "→",
      ", ".join(f"{d['name']} {d['prob']}%" for d in res["distribution"][:3]))
print("AI분야 개수 :", len(res["fields"]), "→",
      ", ".join(f"{f['name']}({f['match']}%)" for f in res["fields"]))
print("장점/단점   :", len(res["pros"]), "/", len(res["cons"]))
print("교수유형    :", len(res["professors"]))
print("이미지      :", res["image"])
rep = res["report"] or ""
src = "CLOVA" if len(rep) > 0 and "흔치 않은" not in rep else "폴백(고정)"
print(f"리포트      : [{src}] {rep[:60]}...")
