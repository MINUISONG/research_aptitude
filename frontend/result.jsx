/* 결과 화면 — API에서 데이터 fetch 후 3구역(공개 / 근거 / 다음 행동) 렌더 */

function Skel({ w, h = 13, style }) {
  return <div className="sk sk-line" style={{ width: w, height: h, ...style }}></div>;
}

function RadarChart({ axes, scores }) {
  const ref = React.useRef(null);
  const chartRef = React.useRef(null);
  React.useEffect(() => {
    if (!ref.current || !window.Chart) return;
    const ctx = ref.current.getContext('2d');
    chartRef.current = new window.Chart(ctx, {
      type: 'radar',
      data: {
        labels: axes,
        datasets: [{
          data: scores,
          borderColor: '#4f9cf9',
          backgroundColor: 'rgba(79,156,249,0.18)',
          borderWidth: 2,
          pointBackgroundColor: '#4f9cf9',
          pointBorderColor: '#0d1117',
          pointBorderWidth: 2,
          pointRadius: 4,
          pointHoverRadius: 6,
          fill: true,
          tension: 0.05,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: { duration: 900, easing: 'easeOutCubic' },
        plugins: { legend: { display: false }, tooltip: {
          backgroundColor: '#161b22', borderColor: '#2a313c', borderWidth: 1,
          titleColor: '#e6edf3', bodyColor: '#4f9cf9', padding: 10, displayColors: false,
          titleFont: { family: 'Pretendard', weight: '600' },
          bodyFont: { family: 'ui-monospace', size: 13 },
          callbacks: { label: (c) => c.formattedValue + ' / 10' },
        } },
        scales: {
          r: {
            min: 0, max: 10,
            ticks: { display: false, stepSize: 2.5 },
            grid: { color: 'rgba(255,255,255,0.07)' },
            angleLines: { color: 'rgba(255,255,255,0.07)' },
            pointLabels: {
              color: '#c9d1d9',
              font: { family: 'Pretendard', size: 12.5, weight: '600' },
            },
          },
        },
      },
    });
    return () => { if (chartRef.current) chartRef.current.destroy(); };
  }, [JSON.stringify(scores)]);
  return <div className="radar-wrap"><canvas ref={ref}></canvas></div>;
}

function Result({ token, onRestart, onError }) {
  const [r, setR] = React.useState(null);
  const [active, setActive] = React.useState(false);
  const [scrolled, setScrolled] = React.useState(false);
  const [copied, setCopied] = React.useState(false);
  const [meters, setMeters] = React.useState(false);
  const scrollRef = React.useRef(null);

  // API에서 결과 fetch
  React.useEffect(() => {
    if (!token) { onError && onError(); return; }
    window.RP_API.result(token)
      .then((data) => {
        setR(data);
        setTimeout(() => setActive(true), 120);
        setTimeout(() => setMeters(true), 1400);
      })
      .catch(() => onError && onError());
  }, [token]);

  const name = useScramble(r ? r.character_name : '', active, 34);
  const superShown = useReveal(700, active);
  const growthShown = useReveal(1600, active);
  const reportShown = useReveal(2700, active);

  function onScroll(e) { setScrolled(e.target.scrollTop > 230); }
  function share() {
    const url = window.location.origin + '/?result=' + token;
    if (navigator.clipboard) navigator.clipboard.writeText(url).catch(() => {});
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  }

  // fetch 전 로딩
  if (!r) {
    return (
      <div className="screen">
        <div className="ld"><div className="spinner"></div>
          <p className="ld-title">결과를 불러오는 중...</p>
        </div>
      </div>
    );
  }

  const hasFields = r.fields && r.fields.length > 0;

  return (
    <div className="screen">
      <div className={'rs-sticky' + (scrolled ? ' show' : '')}>
        <div className="nm">{r.character_name} <small>· 결과</small></div>
        <button className="share-mini" onClick={share} aria-label="공유"><Icons.share /></button>
      </div>

      <div className="scroll rs" ref={scrollRef} onScroll={onScroll}>

        {/* ===== ZONE A — 캐릭터 공개(요약) ===== */}
        <div className="rs-hero">
          <span className="rs-badge">{r.badge}</span>
          {r.image && (
            <img className="rs-portrait" src={r.image} alt={r.character_name}
                 onError={(e) => { e.target.style.display = 'none'; }} />
          )}
          <h1 className="rs-name">
            {name || ' '}<span className="cursor">_</span>
          </h1>
          <p className="rs-empathy">{r.empathy}</p>

          <div className="rs-super">
            <div className="lab">SUPERPOWER</div>
            {superShown
              ? <div className="txt fade-in">{r.superpower}</div>
              : <div style={{ marginTop: 8 }}><Skel w="100%" /><Skel w="62%" /></div>}
          </div>
        </div>

        {/* ===== ZONE B — 레이더 차트 + 확률분포 + 장단점(근거) ===== */}
        <div className="rs-sec">
          <div className="zone-tag">근거 · DATA<span className="ln"></span></div>
          <RadarChart axes={r.axes} scores={r.scores} />
          <div className="radar-cap">
            깊이 {r.scores[0]} · 단독 {r.scores[1]} · 이론 {r.scores[2]} · 안정 {r.scores[3]} (0~10)
          </div>
        </div>

        {r.distribution && r.distribution.length > 0 && (
          <div className="rs-sec">
            <div className="zone-tag">베이지안 확률 분포<span className="ln"></span></div>
            <div className="dist-head">
              <span className="dist-certainty">{r.certainty}%</span>
              <span className="dist-msg">
                {r.certainty >= 60
                  ? `확실한 ${r.character_name}`
                  : `경계형 — ${r.distribution[0].name} vs ${r.distribution[1] ? r.distribution[1].name : ''}`}
              </span>
            </div>
            <div className="dist-list">
              {r.distribution.slice(0, 4).map((d, i) => (
                <div className={'dist-row' + (i === 0 ? ' top' : '')} key={d.id}>
                  <span className="dist-name">{d.name}</span>
                  <div className="dist-track"><i style={{ width: (meters ? d.prob : 0) + '%' }}></i></div>
                  <span className="dist-pct">{d.prob}%</span>
                </div>
              ))}
            </div>
            <p className="dist-note">// 답변마다 8개 후보 확률을 갱신해 가장 헷갈리는 질문을 골랐습니다</p>
          </div>
        )}

        <div className="rs-sec">
          <div className="pc-grid">
            <div>
              <div className="pc-head pro">강점 <span className="n">／ {r.pros.length}</span></div>
              <div className="pc-list">
                {r.pros.map((p, i) => (
                  <div className="pc-item pro" key={i}><span className="mk">0{i + 1}</span><span>{p}</span></div>
                ))}
              </div>
            </div>
            <div>
              <div className="pc-head con">약점 <span className="n">／ {r.cons.length}</span></div>
              <div className="pc-list">
                {r.cons.map((c, i) => (
                  <div className="pc-item con" key={i}><span className="mk">0{i + 1}</span><span>{c}</span></div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* ===== ZONE C — 성장 가이드 + 공유(다음 행동) ===== */}
        <div className="rs-sec">
          <div className="zone-tag">다음 행동 · NEXT<span className="ln"></span></div>
          {growthShown ? (
            <div className="growth fade-in">
              <div className="lab">지금 당장 할 일</div>
              <div className="act">{r.growth}</div>
              <div className="why">{r.growth_why}</div>
            </div>
          ) : (
            <div className="growth">
              <div className="lab">지금 당장 할 일</div>
              <div style={{ marginTop: 12 }}><Skel w="90%" h={16} /><Skel w="55%" h={16} /></div>
            </div>
          )}
        </div>

        <div className="rs-sec">
          <div className="zone-tag">어울리는 교수 유형<span className="ln"></span></div>
          <div className="prof-list">
            {r.professors.map((p, i) => (
              <div className="prof" key={i}>
                <span className="rk">{p.rank}</span>
                <div className="info">
                  <div className="nm">{p.name}</div>
                  <div className="ds">{p.desc}</div>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="rs-sec">
          <div className="zone-tag">어울리는 AI 분야 TOP 3<span className="ln"></span></div>
          {hasFields ? (
            <div className="field-list">
              {r.fields.map((f, i) => (
                <div className="field" key={i}>
                  <div className="field-top">
                    <div className="field-name"><span className="field-rank">#{f.rank || i + 1}</span>{f.name}</div>
                    {f.match != null && <span className="field-match">{f.match}%</span>}
                  </div>
                  <div className="field-why">{f.why}</div>
                  {f.match != null && (
                    <div className="field-meter"><i style={{ width: (meters ? f.match : 0) + '%' }}></i></div>
                  )}
                </div>
              ))}
            </div>
          ) : (
            <p className="report" style={{ opacity: 0.6 }}>
              분야 추천을 준비 중입니다. (pgvector RAG 연동 예정)
            </p>
          )}
        </div>

        <div className="rs-sec">
          <div className="zone-tag">개인화 리포트<span className="ln"></span></div>
          {reportShown ? (
            <p className="report fade-in">{r.report}</p>
          ) : (
            <div style={{ marginTop: 4 }}>
              {['100%','100%','100%','94%','100%','48%'].map((w, i) => <Skel key={i} w={w} />)}
            </div>
          )}
        </div>

        <div className="rs-share">
          <button className="btn-primary" onClick={share}>
            <Icons.link /> {copied ? '링크 복사됨!' : '결과 공유하기'}
          </button>
          <button className="btn-outline" onClick={onRestart}>
            <Icons.retry /> 다시 해보기
          </button>
          <p className="share-feed">// 공유 링크는 session_token 기반으로 생성됩니다</p>
        </div>
      </div>
    </div>
  );
}

Object.assign(window, { Result });
