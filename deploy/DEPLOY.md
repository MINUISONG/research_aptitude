# 배포 가이드 — 나는 어떤 연구자입니까

현재 상황: 코드는 Ncloud Windows VM(`naver-ai-001`, 공인 101.79.16.186)에서 개발·검증 완료.
DB(`10.0.2.6`)는 같은 VPC라 양쪽 서버에서 그대로 접속됨. 테이블·문항(24개)은 이미 시드됨.

---

## 경로 A — 빠른 공개 (Windows VM 포트 개방, 0분 배포)

이미 이 Windows VM에서 앱이 돌고 있으므로, **ACG에서 포트만 열면** 바로 외부 접속 가능.

1. Ncloud 콘솔 → Server → `naver-ai-001` → ACG → 인바운드 규칙 추가
   - 프로토콜 TCP, 포트 `8000`, 접근 소스 `0.0.0.0/0`
2. Windows에서 서버를 `0.0.0.0`로 실행 (방화벽 인바운드도 8000 허용):
   ```powershell
   New-NetFirewallRule -DisplayName "researcher 8000" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow
   cd C:\Users\Administrator\Downloads\claude-code\researcher-aptitude\backend
   python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```
3. 접속: `http://101.79.16.186:8000`

> 발표·데모용으로 가장 빠름. 단, Windows 콘솔에서 uvicorn이 떠 있어야 함.

---

## 경로 B — 정식 배포 (Ubuntu data-server-01, nginx + systemd)

`data-server-01` (공인 101.79.11.231)에 올려 80포트로 서비스.

### B-1. 코드 전송 (Mac 터미널에서)
```bash
# 방법 1: git (레포 있으면)
ssh root@101.79.11.231 "git clone <레포> /root/researcher-aptitude"

# 방법 2: 로컬 폴더 직접 전송 (레포 없으면)
#   먼저 Windows에서 researcher-aptitude 폴더를 Mac으로 받은 뒤:
scp -r ./researcher-aptitude root@101.79.11.231:/root/
```

### B-2. .env 작성 (서버에서)
```bash
ssh root@101.79.11.231
cat > /root/researcher-aptitude/backend/.env << 'ENV'
DATABASE_URL=postgresql+asyncpg://naver1:<DB비번>@10.0.2.6:5432/naver
CLOVA_API_KEY=<재발급한 CLOVA 키>
CLOVA_API_URL=https://clovastudio.stream.ntruss.com/testapp/v1/chat-completions/HCX-003
OLLAMA_URL=http://localhost:11434
ALLOWED_ORIGINS=http://101.79.11.231
ENV
```

### B-3. 배포 스크립트 실행 (서버에서)
```bash
bash /root/researcher-aptitude/deploy/deploy.sh
```
→ venv 생성, 의존성 설치, systemd 등록, nginx 설정, 헬스체크까지 자동.

### B-4. ACG 포트 개방
Ncloud 콘솔 → `data-server-01` ACG → 인바운드 TCP `80` 소스 `0.0.0.0/0`

### B-5. 접속
`http://101.79.11.231`

---

## (선택) pgvector RAG 실시간화 — Ollama

현재 AI 분야 Top3는 캐릭터별 큐레이션으로 동작. 실시간 임베딩 RAG로 바꾸려면 서버에 Ollama 설치:
```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama pull nomic-embed-text          # 274M, CPU로 동작 (GPU 불필요)
# 17개 AI 분야 임베딩 적재 (추후 seed_fields.py 작성 시)
```
CPU로 충분하며, 미설치 시 자동으로 큐레이션 폴백 사용.

---

## 운영 명령 (Ubuntu)
```bash
systemctl status researcher-api      # 상태
journalctl -u researcher-api -f      # 로그
systemctl restart researcher-api     # 재시작
curl http://127.0.0.1:8000/health    # 헬스체크
```
