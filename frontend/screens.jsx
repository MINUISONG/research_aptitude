/* 온보딩 · 설문(적응형) · 로딩 · 오류 · 빈 상태 */

function Onboarding({ onStart }) {
  const d = window.RP_DATA.onboarding;
  return (
    <div className="screen">
      <div className="ob">
        <div className="ob-eyebrow">{d.eyebrow}</div>

        <div className="ob-hero">
          <h1 className="ob-title">
            5분 뒤,<br/>당신의 <span className="hl">연구 본능</span>을<br/>마주합니다.
          </h1>
          <p className="ob-lead">
            정답도 등수도 없는 테스트.<br/>솔직할수록 정확합니다.
          </p>

          <div className="ob-meta">
            <span className="chip">맞춤형 문항</span>
            <span className="chip">약 3분</span>
            <span className="chip">A / B / C 선택</span>
          </div>
        </div>

        <div className="ob-foot">
          <button className="btn-primary" onClick={onStart}>
            시작하기 <Icons.arrow />
          </button>
          <p className="ob-note">// 답변에 따라 질문이 달라집니다</p>
        </div>
      </div>
    </div>
  );
}

/* 신뢰도 기반 적응형 설문:
   1단계 게이트웨이 4문항(A/B/C) → 불확실(B) 축마다 서버가 한 문항씩 결정,
   결과가 확실해지면 그 축 종료 → 제출 */
function Survey({ onDone, onError }) {
  const [phase, setPhase] = React.useState('loading');     // loading|gateway|detail|submitting
  const [gatewayQs, setGatewayQs] = React.useState([]);
  const [gIdx, setGIdx] = React.useState(0);               // 게이트웨이 인덱스
  const [gatewayAns, setGatewayAns] = React.useState({});  // {axis: "a"/"b"/"c"}
  const [detailAns, setDetailAns] = React.useState({});    // {axis: ["a","b",...]}
  const [curDetail, setCurDetail] = React.useState(null);  // 현재 심화 문항 1개
  const [detailCount, setDetailCount] = React.useState(0);
  const [certainty, setCertainty] = React.useState(0);     // AI 확신도 0~1
  const [picked, setPicked] = React.useState(null);

  React.useEffect(() => {
    window.RP_API.start()
      .then((data) => { setGatewayQs(data.questions); setPhase('gateway'); })
      .catch(onError);
  }, []);

  // 서버에 다음 질문 요청 → 심화문항 받거나 complete면 제출
  async function requestNext(gw, det) {
    try {
      const res = await window.RP_API.next(gw, det);
      if (typeof res.certainty === 'number') setCertainty(res.certainty);
      if (res.phase === 'complete') {
        setPhase('submitting');
        const sub = await window.RP_API.submit(gw, det);
        onDone(sub.session_token);
      } else {
        setCurDetail(res.question);
        setPhase('detail');
        setPicked(null);
      }
    } catch (e) { onError(); }
  }

  function chooseGateway(key) {
    if (picked) return;
    setPicked(key);
    const q = gatewayQs[gIdx];
    const nextAns = { ...gatewayAns, [q.axis]: key };
    setTimeout(() => {
      setGatewayAns(nextAns);
      if (gIdx < gatewayQs.length - 1) {
        setGIdx(gIdx + 1); setPicked(null);
      } else {
        setPhase('thinking');
        requestNext(nextAns, {});   // 게이트웨이 완료 → 첫 심화 또는 종료
      }
    }, 300);
  }

  function chooseDetail(key) {
    if (picked) return;
    setPicked(key);
    const axis = curDetail.axis;
    const arr = (detailAns[axis] || []).concat(key);
    const nextDetail = { ...detailAns, [axis]: arr };
    setTimeout(() => {
      setDetailAns(nextDetail);
      setDetailCount((c) => c + 1);
      setPhase('thinking');
      requestNext(gatewayAns, nextDetail);
    }, 300);
  }

  function goBack() {
    if (phase !== 'gateway' || gIdx === 0) return;
    setGIdx(gIdx - 1);
    setPicked(null);
  }

  // 로딩/판단/제출 중
  if (phase === 'loading' || phase === 'thinking' || phase === 'submitting') {
    const msg = phase === 'submitting' ? '결과를 분석하는 중...'
      : phase === 'thinking' ? '답변을 분석해 다음 질문을 고르는 중...'
      : '질문을 불러오는 중...';
    return (
      <div className="screen">
        <div className="ld"><div className="spinner"></div>
          <p className="ld-title">{msg}</p>
        </div>
      </div>
    );
  }

  // 현재 문항 + 진행률
  let q, choices, stageLabel, countLabel, pct, canBack;
  if (phase === 'gateway') {
    q = gatewayQs[gIdx];
    choices = [
      { k: 'a', label: q.option_a, tag: q.tag_a },
      { k: 'b', label: q.option_b, tag: q.tag_b },
      { k: 'c', label: q.option_c, tag: q.tag_c },
    ];
    stageLabel = '1단계 · 성향 파악';
    countLabel = `${gIdx + 1} / ${gatewayQs.length}`;
    pct = (gIdx / gatewayQs.length) * 40;
    canBack = gIdx > 0;
  } else {  // detail
    q = curDetail;
    choices = [
      { k: 'a', label: q.option_a, tag: q.tag_a },
      { k: 'b', label: q.option_b, tag: q.tag_b },
    ];
    stageLabel = `2단계 · AI 확신 ${Math.round(certainty * 100)}%`;
    countLabel = `${detailCount + 1}개째`;
    pct = 40 + Math.min(certainty, 1) * 58;  // 확신도가 차오르는 진행 바
    canBack = false;  // 서버 적응형이라 뒤로가기 비활성
  }

  const onChoose = phase === 'gateway' ? chooseGateway : chooseDetail;

  return (
    <div className="screen">
      <div className="sv-top">
        <div className="sv-bar">
          <button className="icon-btn" onClick={goBack} disabled={!canBack} aria-label="이전 문항">
            <Icons.back />
          </button>
          <div className="sv-count">
            <b>{stageLabel}</b> · {countLabel}
          </div>
          <div style={{ width: 38 }}></div>
        </div>
        <div className="sv-progress"><i style={{ width: pct + '%' }}></i></div>
      </div>

      <div className="sv-body">
        <div className="sv-qwrap" key={phase + (phase === 'gateway' ? gIdx : detailCount)}>
          <div className="fade-in">
            <span className="sv-axis">{AXIS_KO[q.axis] || q.axis}</span>
            <h2 className="sv-prompt">{q.text}</h2>
          </div>

          <div className="sv-choices">
            {choices.map((c) => (
              <button
                key={c.k}
                className={'ab' + (picked === c.k ? ' sel' : '')}
                onClick={() => onChoose(c.k)}
              >
                <span className="ab-key">{c.k.toUpperCase()}</span>
                <span className="ab-label">{c.label}</span>
                <span className="ab-tag">{c.tag}</span>
              </button>
            ))}
          </div>
        </div>
        <p className="sv-hint">선택하면 자동으로 다음 문항으로 넘어갑니다</p>
      </div>
    </div>
  );
}

const AXIS_KO = {
  depth: '탐구 깊이',
  solo: '작업 방식',
  theory: '연구 태도',
  explore: '리스크 성향',
};

function Loading({ onDone }) {
  const d = window.RP_DATA.loading;
  const [step, setStep] = React.useState(0);
  React.useEffect(() => {
    const si = setInterval(() => setStep((s) => (s + 1) % d.steps.length), 1100);
    const done = setTimeout(onDone, 3200);
    return () => { clearInterval(si); clearTimeout(done); };
  }, []);
  return (
    <div className="screen">
      <div className="ld">
        <div className="spinner"></div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 14, alignItems: 'center' }}>
          <p className="ld-title">{d.title}</p>
          <p className="ld-steps">
            <span className="dotpulse">{d.steps[step]}</span>
          </p>
        </div>
      </div>
    </div>
  );
}

function ErrorState({ onRetry }) {
  return (
    <div className="screen">
      <div className="state-center">
        <div className="state-glyph err">!</div>
        <h2 className="state-title">잠시 후 다시 시도해주세요</h2>
        <p className="state-desc">분석을 불러오지 못했습니다. 잠깐 숨을 고르고 다시 시작하면 됩니다.</p>
        <div className="state-actions">
          <button className="btn-primary" onClick={onRetry}>
            <Icons.retry /> 다시 시작
          </button>
        </div>
      </div>
    </div>
  );
}

function EmptyState({ onStart }) {
  return (
    <div className="screen">
      <div className="state-center">
        <div className="state-glyph empty">?</div>
        <h2 className="state-title">아직 결과가 없습니다</h2>
        <p className="state-desc">먼저 몇 개의 질문에 답해야 당신의 연구자 유형이 나옵니다.</p>
        <div className="state-actions">
          <button className="btn-primary" onClick={onStart}>
            <Icons.arrow /> 설문 시작하기
          </button>
        </div>
      </div>
    </div>
  );
}

Object.assign(window, { Onboarding, Survey, Loading, ErrorState, EmptyState });
