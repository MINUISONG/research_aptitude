"""
CLOVA Studio API 연결 테스트
실행: python scripts/test_clova_api.py
"""
import httpx, os, uuid
from dotenv import load_dotenv

load_dotenv()

url = os.getenv("CLOVA_API_URL")
headers = {
    "Authorization": f"Bearer {os.getenv('CLOVA_API_KEY')}",
    "X-NCP-CLOVASTUDIO-REQUEST-ID": str(uuid.uuid4()),
    "Content-Type": "application/json",
    "Accept": "application/json",
}
payload = {
    "messages": [{"role": "user", "content": "안녕하세요. 한 줄로 응답해주세요."}],
    "maxTokens": 100,
    "temperature": 0.5,
}

r = httpx.post(url, json=payload, headers=headers, timeout=30)
print("Status:", r.status_code)
if r.status_code == 200:
    data = r.json()
    content = data.get("result", {}).get("message", {}).get("content", "")
    print("Response length:", len(content), "chars")
    print("CLOVA Studio API OK")
else:
    print("Error status:", r.status_code)
    print("CLOVA Studio API FAIL")
