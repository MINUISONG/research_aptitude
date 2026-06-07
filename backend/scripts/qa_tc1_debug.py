"""TC1 단독 디버그 + CLOVA 폴백 단위 확인. 출력은 UTF-8 파일로 직접 기록."""
import time
import asyncio
import httpx

BASE = "http://localhost:8000"
out = []


def log(*a):
    line = " ".join(str(x) for x in a)
    out.append(line)


def tc1_timed():
    gw = {"depth": "c", "solo": "a", "theory": "c", "explore": "c"}
    detail = {}
    t0 = time.time()
    g = httpx.get(f"{BASE}/api/survey/start", timeout=15)
    log("start:", g.status_code, "gateway질문수=", len(g.json().get("questions", [])),
        f"{time.time()-t0:.2f}s")
    while True:
        r = httpx.post(f"{BASE}/api/survey/next",
                       json={"gateway": gw, "detail": detail}, timeout=15).json()
        if r["phase"] == "complete":
            break
        ax = r["question"]["axis"]
        detail.setdefault(ax, []).append("b")
    log("next 완료, 심화수=", sum(len(v) for v in detail.values()),
        f"{time.time()-t0:.2f}s")
    t1 = time.time()
    sub = httpx.post(f"{BASE}/api/survey/submit",
                     json={"gateway": gw, "detail": detail}, timeout=60)
    log("submit:", sub.status_code, f"소요={time.time()-t1:.2f}s")
    s = sub.json()
    res = httpx.get(f"{BASE}/api/report/{s['session_token']}", timeout=15).json()
    rep = res.get("report", "") or ""
    log("character:", s["character_name"], "확신도:", f"{s['certainty']*100:.0f}%")
    log("report 길이:", len(rep), "| 앞부분:", rep[:50].replace("\n", " "))
    log("report 출처추정:", "CLOVA생성" if rep and "당신은" in rep[:6] else "폴백/기타")
    # 필드 완전성
    for k in ["empathy", "superpower", "growth", "fields", "professors", "pros", "cons"]:
        v = res.get(k)
        n = len(v) if isinstance(v, (list, str)) else v
        log(f"  {k}: len/val={n}")


async def clova_inject_bad_url():
    """clova.generate_report에 깨진 URL 주입 → None 반환 확인 (폴백 트리거 단위검증)."""
    from app.config import settings
    from app.services import clova
    orig = settings.CLOVA_API_URL
    settings.CLOVA_API_URL = "http://127.0.0.1:9/broken-clova-endpoint"
    try:
        r = await clova.generate_report("새벽 3시 유레카형",
                                        {"depth": 8.0, "solo": 2.0, "theory": 8.0, "explore": 8.0},
                                        0.83)
        log("\n[CLOVA 폴백 단위검증] 깨진 URL 주입 → generate_report 반환:", repr(r))
        log("  → None 이면 PASS (report.py에서 char fallback_report로 폴백됨)")
    finally:
        settings.CLOVA_API_URL = orig


def main():
    try:
        tc1_timed()
    except Exception as e:
        log("TC1 예외:", repr(e))
    try:
        asyncio.run(clova_inject_bad_url())
    except Exception as e:
        log("CLOVA 단위검증 예외:", repr(e))
    with open("scripts/qa_tc1_debug.out", "w", encoding="utf-8") as f:
        f.write("\n".join(out))


if __name__ == "__main__":
    main()
