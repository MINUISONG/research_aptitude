from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.config import settings
from app.routers import survey, report, admin

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 테이블 생성은 scripts/create_tables.py 로 별도 실행
    yield

app = FastAPI(title="나는 어떤 연구자입니까 API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS.split(","),
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

app.include_router(survey.router, prefix="/api/survey", tags=["survey"])
app.include_router(report.router, prefix="/api/report", tags=["report"])
app.include_router(admin.router, prefix="/api/admin", tags=["admin"])

@app.get("/health")
async def health():
    return {"status": "ok"}

# 프론트엔드 정적 파일 서빙 (라우터 등록 이후에 마운트)
FRONTEND_DIR = Path(__file__).parent.parent.parent / "frontend"
app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
