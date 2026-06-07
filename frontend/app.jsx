/* 앱 상태 머신 + 디바이스 프레임 + 리뷰용 화면 네비 */
const { useState, useEffect, useRef, useCallback } = React;

const SCREENS = [
  { id: 'onboarding', label: '온보딩' },
  { id: 'survey',     label: '설문' },
  { id: 'loading',    label: '로딩' },
  { id: 'result',     label: '결과' },
  { id: 'error',      label: '오류' },
  { id: 'empty',      label: '빈 상태' },
];

function App() {
  const [screen, setScreen] = useState('onboarding');
  const [scale, setScale] = useState(1);
  const [token, setToken] = useState(null);   // 설문 제출 후 받은 session_token
  const stageRef = useRef(null);

  // 뷰포트에 맞춰 폰 프레임 스케일(레터박스)
  useEffect(() => {
    function fit() {
      const padV = 56, padH = 32, rail = 58, gap = 22;
      const availH = window.innerHeight - padV - rail - gap;
      const availW = window.innerWidth - padH;
      const s = Math.min(1, availH / 844, availW / 390);
      setScale(s < 0.4 ? 0.4 : s);
    }
    fit();
    window.addEventListener('resize', fit);
    return () => window.removeEventListener('resize', fit);
  }, []);

  const go = useCallback((s) => setScreen(s), []);

  // 설문 제출 완료 → 토큰 저장 후 로딩 화면
  const onSurveyDone = useCallback((sessionToken) => {
    setToken(sessionToken);
    go('loading');
  }, [go]);

  let view = null;
  if (screen === 'onboarding') view = <Onboarding onStart={() => go('survey')} />;
  else if (screen === 'survey') view = <Survey onDone={onSurveyDone} onError={() => go('error')} />;
  else if (screen === 'loading') view = <Loading onDone={() => go('result')} />;
  else if (screen === 'result') view = <Result token={token} onRestart={() => go('onboarding')} onError={() => go('error')} />;
  else if (screen === 'error') view = <ErrorState onRetry={() => go('onboarding')} />;
  else if (screen === 'empty') view = <EmptyState onStart={() => go('survey')} />;

  return (
    <div className="stage" ref={stageRef}>
      <div className="phone-scaler" style={{ transform: `scale(${scale})` }}>
        <div className="phone">
          <div className="phone-screen">
            <StatusBar />
            {React.cloneElement(view, { key: screen })}
          </div>
        </div>
      </div>

      <div className="nav-rail">
        <span className="lbl">화면</span>
        {SCREENS.map((s) => (
          <button
            key={s.id}
            className={'nav-pill' + (screen === s.id ? ' on' : '')}
            onClick={() => go(s.id)}
          >
            {s.label}
          </button>
        ))}
      </div>
      <p className="demo-note">적응형 설문 · Ncloud Cloud DB + CLOVA Studio 연동</p>
    </div>
  );
}

ReactDOM.createRoot(document.getElementById('root')).render(<App />);
