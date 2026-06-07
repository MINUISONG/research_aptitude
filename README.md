# 나는 어떤 연구자입니까

> 베이지안 추론으로 8가지 연구자 유형을 **확률**로 진단하는 적응형 성향 검사 웹앱.

대학원 진학 전, A/B(/C) 선택형 질문에 답하면 AI가 답변마다 8개 캐릭터 확률을 갱신해
**꼭 필요한 질문만** 골라 던지고, 확신도가 충분해지면 멈춰 결과를 보여줍니다.

---

## 1. 목적 / 문제

- **대상:** 대학원 진학을 고려 중인 학부생·졸업생 (모바일 비중 높음)
- **문제:** 자신의 연구 성향(깊이/넓이·단독/협업·이론/실용·안정/탐험)을 객관적으로 알기 어렵고,
  기존 테스트는 문항이 고정·과다하며 경계에 있는 사람도 하나로 억지 분류한다.
- **해결:** 적응형 질문(사람마다 7~16문항) + 결과를 **확률 분포 + 확신도**로 제시.
  경계형이면 "경계형(예: 41% vs 38%)"으로 정직하게 표시.

---

## 2. 핵심 기능

| 기능 | 설명 |
|------|------|
| 적응형 설문 | 게이트웨이 4문항(A/B/C) → 베이지안 정보이득으로 심화 질문 1개씩 선택 |
| 종료 조건 | 심화 최소 3개 보장 → top 확률 ≥ 60%까지 (안전 상한 12) |
| 캐릭터 분류 | 8개 후보 사후확률 → 1위 + **확률 분포 8개** + 확신도 |
| 4축 레이더 | 깊이·단독·이론·안정 시각화 (Chart.js) |
| AI 분야 Top3 | 캐릭터별 적합 분야 (pgvector RAG는 서버 옵션, 기본은 큐레이션) |
| 개인화 리포트 | CLOVA Studio(HyperCLOVA X)로 4축 점수 기반 생성, 실패 시 고정 텍스트 폴백 |
| 결과 공유 | session_token 기반 URL |

8개 캐릭터: 새벽 3시 유레카형 / 일단 GPU 돌려봐형 / 논문 하나만 더 읽을게형 /
아 그거 내가 3년 전에형 / 마감 전날 각성형 / 6개 프로젝트 동시진행형 /
레퍼런스 오타 못 참는형 / 새벽 연구실 스토리 올리는형

---

## 3. 기술 스택

| 레이어 | 기술 |
|--------|------|
| Frontend | React 18 + Babel (CDN, 빌드리스) + Chart.js + Pretendard |
| Backend | FastAPI + SQLAlchemy(async) + asyncpg |
| DB | Ncloud Cloud DB for PostgreSQL 15 (+ pgvector) |
| AI 분류 | 베이지안 추론 (순수 계산, CPU) |
| AI 생성 | CLOVA Studio API (HCX-003) |
| 인프라 | Ncloud VM + Cloud DB + VPC/ACG |

> Claude/Anthropic API는 사용하지 않습니다. 한국어 생성은 Naver Cloud CLOVA Studio만 사용.

---

## 4. 프로젝트 구조

```
researcher-aptitude/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI 앱 + 프론트 정적 서빙
│   │   ├── config.py            # 환경변수(.env)
│   │   ├── database.py          # async 엔진/세션
│   │   ├── routers/
│   │   │   ├── survey.py        # GET /start · POST /next(적응형) · POST /submit
│   │   │   ├── report.py        # GET /{token} 결과 9섹션 + 확률분포
│   │   │   └── admin.py         # /stats (Phase 2 더미)
│   │   ├── services/
│   │   │   ├── bayesian.py      # 베이지안 추론 엔진(분류+질문선택)
│   │   │   ├── scoring.py       # 4축 점수(레이더)
│   │   │   ├── clova.py         # CLOVA 리포트 생성
│   │   │   └── characters.py    # 캐릭터·분야 로더
│   │   └── models/              # survey_sessions / questions / ai_fields
│   ├── data/
│   │   ├── characters.json      # 8캐릭터 정적 데이터 + 폴백
│   │   └── character_fields.json# 캐릭터별 AI 분야 Top3
│   ├── scripts/                 # 테이블생성/시드/테스트/QA
│   ├── requirements.txt
│   └── .env                     # 비밀값 (git 제외)
├── frontend/                    # index.html + jsx + css + images + fonts
├── deploy/                      # systemd / nginx / deploy.sh / DEPLOY.md
└── docs: CLAUDE.md / PROJECT_REPORT.md / FUNCTION_TEST_PLAN.md / PPT_EVIDENCE.md
```

---

## 5. 실행 방법 (로컬)

### 5-1. 사전 준비
- Python 3.11+ (3.13 검증됨), Ncloud Cloud DB(PostgreSQL+pgvector) 접근
- `backend/.env` 작성:
  ```env
  DATABASE_URL=postgresql+asyncpg://<DB_USER>:<DB_PASS>@<DB_HOST>:5432/<DB_NAME>
  CLOVA_API_KEY=<nv-로 시작하는 CLOVA 키>
  CLOVA_API_URL=https://clovastudio.stream.ntruss.com/testapp/v1/chat-completions/HCX-003
  OLLAMA_URL=http://localhost:11434
  ALLOWED_ORIGINS=http://localhost:8000
  ```

### 5-2. 설치 & 초기화 & 실행
```bash
cd backend
pip install -r requirements.txt

# 테이블 생성(최초 1회) — DB 계정에 CREATE 권한 필요
python scripts/create_tables.py
# 문항 24개 시드(최초 1회)
python scripts/seed_questions.py

# 서버 실행
uvicorn app.main:app --host 0.0.0.0 --port 8000
```
→ 브라우저에서 **http://localhost:8000**

> Cloud DB 권한 오류(`permission denied for schema public`) 시:
> DB 관리자로 `GRANT CREATE ON SCHEMA public TO <DB_USER>;` 1회 실행.

---

## 6. API 요약

| 메서드 | 경로 | 설명 |
|--------|------|------|
| GET | `/api/survey/start` | 게이트웨이 4문항 |
| POST | `/api/survey/next` | 지금까지 답변 → 다음 심화 질문 1개 (또는 complete) + 확신도 |
| POST | `/api/survey/submit` | 제출 → session_token + 캐릭터 + 확신도 |
| GET | `/api/report/{session_token}` | 결과 9섹션 + 확률분포 |
| GET | `/health` | 헬스체크 |

---

## 7. 테스트

```bash
$env:PYTHONIOENCODING="utf-8"   # (Windows) 한글 출력
python scripts/qa_function_test.py     # API 7케이스
python scripts/qa_clova_inject.py      # CLOVA 폴백 단위검증
python scripts/test_adaptive.py        # 적응형/8캐릭터 도달성
```
- 최신 결과: **PASS 7 / FAIL 0** (상세: `FUNCTION_TEST_PLAN.md`)
- 8개 캐릭터 전부 도달 가능(확신도 83~96%), 결정론(동일 입력=동일 결과) 확인

---

## 8. 배포

- **빠른 공개:** 서버 `0.0.0.0:8000` + 방화벽/ACG 8000 개방 → `http://<공인IP>:8000`
- **정식 배포:** Ubuntu VM에 `deploy/deploy.sh` (nginx + systemd, 80포트)
- 상세: `deploy/DEPLOY.md`

---

## 9. 개선 방향

- 정식 RAG: 서버 Ollama(nomic-embed-text, CPU) + pgvector로 AI 분야 실시간 추천
- CLOVA 콜드스타트 대응: submit 비동기화 또는 데모 전 워밍업
- `admin/stats` 실제 집계 구현
- 모바일 실기기 UX 점검

---

## 10. 보안 주의

- `.env`(DB 비번·CLOVA 키)는 git 커밋 금지(`.gitignore` 포함), 화면/슬라이드 노출 금지
- 발표 캡처 시 DB 사설 IP·서버 공인 IP·키 값 마스킹 (`PPT_EVIDENCE.md` §9 참고)
