"""
pgvector 연결 테스트
실행: python scripts/test_pgvector.py
"""
import asyncio, asyncpg, os
from dotenv import load_dotenv

load_dotenv()

async def main():
    url = os.getenv("DATABASE_URL").replace("+asyncpg", "")
    try:
        conn = await asyncpg.connect(url)
        await conn.execute("CREATE EXTENSION IF NOT EXISTS vector;")
        version = await conn.fetchval(
            "SELECT extversion FROM pg_extension WHERE extname='vector';"
        )
        print(f"✅ pgvector 연결 성공 — 버전: {version}")
        await conn.close()
    except Exception as e:
        print(f"❌ 연결 실패: {e}")

asyncio.run(main())
