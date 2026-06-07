"""TC5: CLOVA 실패 시 폴백 단위검증. 깨진 URL 주입 → generate_report None 반환."""
import asyncio
from app.config import settings
from app.services import clova


async def main():
    out = []
    orig = settings.CLOVA_API_URL

    # 1) 연결 불가 URL
    settings.CLOVA_API_URL = "http://127.0.0.1:9/broken-clova"
    r1 = await clova.generate_report(
        "새벽 3시 유레카형",
        {"depth": 8.0, "solo": 2.0, "theory": 8.0, "explore": 8.0}, 0.83)
    out.append(f"[연결불가 URL] generate_report -> {r1!r} => "
               f"{'PASS(None)' if r1 is None else 'FAIL'}")

    # 2) 200 아닌 응답 (httpbin 대용으로 status 404 주는 엔드포인트가 없으니, 잘못된 호스트로 충분)
    settings.CLOVA_API_URL = "http://localhost:8000/api/report/does-not-exist"
    r2 = await clova.generate_report(
        "마감 전날 각성형",
        {"depth": 2.0, "solo": 2.0, "theory": 2.0, "explore": 8.0}, 0.5)
    out.append(f"[비200 응답(404)] generate_report -> {r2!r} => "
               f"{'PASS(None)' if r2 is None else 'FAIL'}")

    settings.CLOVA_API_URL = orig
    with open("scripts/qa_clova_inject.out", "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    asyncio.run(main())
