"""기능 QA 테스트 러너 (test-lead).
7개 테스트 케이스를 실제 API 호출로 실행하고 PASS/FAIL을 출력한다.
출력은 stdout → 파일 리다이렉트로 받는다.
"""
import json
import httpx

BASE = "http://localhost:8000"
results = []  # (id, name, verdict, detail)


def rec(tid, name, ok, detail=""):
    verdict = "PASS" if ok is True else ("FAIL" if ok is False else "주의")
    results.append((tid, name, verdict, detail))
    print(f"[{verdict}] {tid} {name}")
    if detail:
        print(f"       {detail}")


def run_full_flow(gw, detail_answer="b"):
    """start→next 반복→submit→report. detail_answer: 'b' 고정 또는 'alt' 번갈아"""
    detail = {}
    g = httpx.get(f"{BASE}/api/survey/start", timeout=15)
    next_count = 0
    flip = 0
    while True:
        r = httpx.post(f"{BASE}/api/survey/next",
                       json={"gateway": gw, "detail": detail}, timeout=15).json()
        if r["phase"] == "complete":
            break
        ax = r["question"]["axis"]
        if detail_answer == "alt":
            ans = "b" if flip % 2 == 0 else "a"
            flip += 1
        else:
            ans = detail_answer
        detail.setdefault(ax, []).append(ans)
        next_count += 1
        if next_count > 30:
            raise RuntimeError("next loop exceeded 30 (무한루프 의심)")
    sub = httpx.post(f"{BASE}/api/survey/submit",
                     json={"gateway": gw, "detail": detail}, timeout=60)
    return g, detail, sub


# ── TC1: 정상 플로우 ──────────────────────────────────────────────
def tc1():
    gw = {"depth": "c", "solo": "a", "theory": "c", "explore": "c"}
    try:
        g, detail, sub = run_full_flow(gw, "b")
        if g.status_code != 200:
            return rec("TC1", "정상 플로우", False, f"start {g.status_code}")
        gq = g.json()
        gw_count = len(gq.get("questions", []))
        if sub.status_code != 200:
            return rec("TC1", "정상 플로우", False, f"submit {sub.status_code} {sub.text[:100]}")
        s = sub.json()
        res = httpx.get(f"{BASE}/api/report/{s['session_token']}", timeout=15)
        if res.status_code != 200:
            return rec("TC1", "정상 플로우", False, f"report {res.status_code}")
        rj = res.json()
        required = ["session_token", "status", "badge", "character_id", "character_name",
                    "image", "empathy", "superpower", "axes", "scores", "pros", "cons",
                    "growth", "growth_why", "professors", "fields", "report",
                    "distribution", "certainty"]
        missing = [k for k in required if k not in rj]
        empties = [k for k in ["character_name", "empathy", "superpower", "report"]
                   if not rj.get(k)]
        ok = (sub.status_code == 200 and not missing and len(rj["scores"]) == 4
              and len(rj["distribution"]) == 8 and len(rj["fields"]) >= 1)
        detail_msg = (f"gateway질문={gw_count}, char={s['character_name']}, "
                      f"확신도={s['certainty']*100:.0f}%, 분포={len(rj['distribution'])}, "
                      f"분야={len(rj['fields'])}, 누락필드={missing}, 빈값={empties}")
        rec("TC1", "정상 플로우 start→next→submit→report", ok, detail_msg)
    except Exception as e:
        rec("TC1", "정상 플로우", False, f"예외: {e!r}")


# ── TC2: 게이트웨이 4개 미만 submit → 422 ─────────────────────────
def tc2():
    try:
        gw = {"depth": "c", "solo": "a", "theory": "c"}  # 3개
        r = httpx.post(f"{BASE}/api/survey/submit",
                       json={"gateway": gw, "detail": {}}, timeout=15)
        ok = r.status_code == 422
        rec("TC2", "게이트웨이 4개 미만 submit→422", ok,
            f"status={r.status_code}, body={r.text[:120]}")
    except Exception as e:
        rec("TC2", "게이트웨이 4개 미만", False, f"예외: {e!r}")


# ── TC3: 존재하지 않는 token report → 404 ─────────────────────────
def tc3():
    try:
        r = httpx.get(f"{BASE}/api/report/nonexistent-token-zzz-0000", timeout=15)
        ok = r.status_code == 404
        rec("TC3", "없는 session_token report→404", ok,
            f"status={r.status_code}, body={r.text[:120]}")
    except Exception as e:
        rec("TC3", "없는 token report", False, f"예외: {e!r}")


# ── TC4: 잘못된 body(필드 누락) next/submit → 4xx ─────────────────
def tc4():
    try:
        # gateway 필드 자체 누락
        r1 = httpx.post(f"{BASE}/api/survey/next", json={"detail": {}}, timeout=15)
        r2 = httpx.post(f"{BASE}/api/survey/submit", json={}, timeout=15)
        # 완전 빈 / 잘못된 타입
        r3 = httpx.post(f"{BASE}/api/survey/next", json={"gateway": "notadict"}, timeout=15)
        codes = [r1.status_code, r2.status_code, r3.status_code]
        ok = all(400 <= c < 500 for c in codes)
        rec("TC4", "잘못된 body next/submit→4xx", ok,
            f"next(no gw)={r1.status_code}, submit(empty)={r2.status_code}, "
            f"next(bad type)={r3.status_code}")
    except Exception as e:
        rec("TC4", "잘못된 body", False, f"예외: {e!r}")


# ── TC6: 결정론 (동일 입력 3회 → 같은 캐릭터/점수) ────────────────
def tc6():
    try:
        gw = {"depth": "c", "solo": "a", "theory": "c", "explore": "c"}
        outs = []
        for _ in range(3):
            _, detail, sub = run_full_flow(gw, "b")
            s = sub.json()
            outs.append((s["character_id"], tuple(sorted(s["scores"].items())),
                         round(s["certainty"], 4)))
        same = all(o == outs[0] for o in outs)
        rec("TC6", "결정론(동일입력 3회 동일결과)", same,
            f"char/score/certainty 3회: "
            f"{[ (o[0], o[2]) for o in outs ]}")
    except Exception as e:
        rec("TC6", "결정론", False, f"예외: {e!r}")


# ── TC7: 경계 확신도 (모든 축 B + 번갈아 답변) ────────────────────
def tc7():
    try:
        gw = {"depth": "b", "solo": "b", "theory": "b", "explore": "b"}
        _, detail, sub = run_full_flow(gw, "alt")
        s = sub.json()
        res = httpx.get(f"{BASE}/api/report/{s['session_token']}", timeout=15).json()
        certainty_pct = res["certainty"]  # 1위 %
        dist = res["distribution"]
        top1 = dist[0]["prob"] if dist else 0
        top2 = dist[1]["prob"] if len(dist) > 1 else 0
        gap = top1 - top2
        low_conf = certainty_pct < 60
        close = gap < 15  # 상위 2개 접전 (15%p 이내)
        ok = low_conf and close
        rec("TC7", "경계 확신도(모든축B+번갈아)", ok,
            f"확신도={certainty_pct}% (<60? {low_conf}), top1={top1}% top2={top2}% "
            f"gap={gap:.1f}%p (접전? {close})")
    except Exception as e:
        rec("TC7", "경계 확신도", False, f"예외: {e!r}")


if __name__ == "__main__":
    print("=== 기능 QA 테스트 실행 ===\n")
    tc1()
    tc2()
    tc3()
    tc4()
    tc6()
    tc7()
    print("\n=== 요약 ===")
    p = sum(1 for r in results if r[2] == "PASS")
    f = sum(1 for r in results if r[2] == "FAIL")
    w = sum(1 for r in results if r[2] == "주의")
    print(f"PASS={p} FAIL={f} 주의={w} (총 {len(results)})")
    payload = json.dumps([{"id": r[0], "name": r[1], "verdict": r[2], "detail": r[3]}
                          for r in results], ensure_ascii=False, indent=2)
    print(payload)
    with open("scripts/qa_result.out", "w", encoding="utf-8") as fp:
        fp.write(f"PASS={p} FAIL={f} 주의={w}\n\n" + payload + "\n")
