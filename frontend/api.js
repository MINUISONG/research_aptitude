/* 백엔드 API 클라이언트 — 같은 오리진(FastAPI)에서 서빙되므로 상대 경로 사용 */
window.RP_API = {
  // 게이트웨이 4문항 조회
  async start() {
    const r = await fetch('/api/survey/start');
    if (!r.ok) throw new Error('start failed');
    return r.json();
  },

  // 지금까지 답변 → 다음 심화 질문 1개 (또는 complete)
  async next(gateway, detail) {
    const r = await fetch('/api/survey/next', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ gateway, detail: detail || {} }),
    });
    if (!r.ok) throw new Error('next failed');
    return r.json();
  },

  // 최종 제출 → session_token + 캐릭터
  async submit(gateway, detail) {
    const r = await fetch('/api/survey/submit', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ gateway, detail }),
    });
    if (!r.ok) throw new Error('submit failed');
    return r.json();
  },

  // 결과 조회 (9섹션 전체)
  async result(token) {
    const r = await fetch('/api/report/' + token);
    if (!r.ok) throw new Error('result failed');
    return r.json();
  },
};
