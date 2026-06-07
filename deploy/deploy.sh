#!/usr/bin/env bash
# 나는 어떤 연구자입니까 — Ubuntu 서버 배포 스크립트
# 사용: 코드가 /root/researcher-aptitude 에 있는 상태에서 실행
#   bash /root/researcher-aptitude/deploy/deploy.sh
set -e

APP=/root/researcher-aptitude
cd "$APP/backend"

echo "==> 1. 시스템 패키지"
apt-get update -y
apt-get install -y python3-venv python3-pip nginx

echo "==> 2. 파이썬 가상환경 + 의존성"
python3 -m venv venv
./venv/bin/pip install --upgrade pip
./venv/bin/pip install -r requirements.txt

echo "==> 3. .env 확인"
if [ ! -f "$APP/backend/.env" ]; then
  echo "!! .env 파일이 없습니다. backend/.env 를 먼저 만들어 주세요."
  exit 1
fi

echo "==> 4. systemd 서비스 등록"
cp "$APP/deploy/researcher-api.service" /etc/systemd/system/researcher-api.service
systemctl daemon-reload
systemctl enable researcher-api
systemctl restart researcher-api

echo "==> 5. nginx 리버스 프록시"
cp "$APP/deploy/nginx-researcher.conf" /etc/nginx/sites-available/researcher
ln -sf /etc/nginx/sites-available/researcher /etc/nginx/sites-enabled/researcher
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl restart nginx

echo "==> 6. 헬스체크"
sleep 2
curl -s http://127.0.0.1:8000/health && echo ""
echo "==> 배포 완료. 외부 접속: http://<공인IP>/  (ACG에서 80 포트 오픈 필요)"
