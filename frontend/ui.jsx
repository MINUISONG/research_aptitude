/* 공통 UI 프리미티브 & 훅 */

function StatusBar() {
  return (
    <div className="statusbar">
      <span>3:14</span>
      <div className="sb-right">
        <div className="sb-bars">
          <i style={{height:'4px'}}></i><i style={{height:'6px'}}></i><i style={{height:'8px'}}></i><i style={{height:'11px'}}></i>
        </div>
        <svg width="16" height="12" viewBox="0 0 16 12" fill="none">
          <path d="M8 11C8.7 11 9.3 10.4 9.3 9.7C9.3 9 8.7 8.4 8 8.4C7.3 8.4 6.7 9 6.7 9.7C6.7 10.4 7.3 11 8 11Z" fill="#e6edf3"/>
          <path d="M3.2 6.4C4.5 5.2 6.2 4.5 8 4.5C9.8 4.5 11.5 5.2 12.8 6.4" stroke="#e6edf3" strokeWidth="1.3" strokeLinecap="round"/>
          <path d="M1 4.2C2.9 2.4 5.4 1.4 8 1.4C10.6 1.4 13.1 2.4 15 4.2" stroke="#e6edf3" strokeWidth="1.3" strokeLinecap="round" opacity="0.5"/>
        </svg>
        <div className="sb-batt"><i></i></div>
      </div>
    </div>
  );
}

/* 글자 디코드(스크램블) 효과 — '유레카' 등장 연출 */
function useScramble(target, active, speed = 38) {
  const [out, setOut] = React.useState('');
  React.useEffect(() => {
    if (!active) { setOut(''); return; }
    const glyphs = 'アイウ독립연구AXBO01∆※研究者光';
    let frame = 0;
    const total = target.length;
    const id = setInterval(() => {
      frame++;
      let s = '';
      for (let i = 0; i < total; i++) {
        if (i < frame * 0.7) s += target[i];
        else if (target[i] === ' ') s += ' ';
        else s += glyphs[Math.floor(Math.random() * glyphs.length)];
      }
      setOut(s);
      if (frame * 0.7 >= total) { clearInterval(id); setOut(target); }
    }, speed);
    return () => clearInterval(id);
  }, [target, active, speed]);
  return out;
}

/* 스켈레톤 → 실제 콘텐츠 순차 표시 훅 */
function useReveal(delay, active) {
  const [shown, setShown] = React.useState(false);
  React.useEffect(() => {
    if (!active) { setShown(false); return; }
    const id = setTimeout(() => setShown(true), delay);
    return () => clearTimeout(id);
  }, [delay, active]);
  return shown;
}

const Icons = {
  back: (p) => (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" {...p}>
      <path d="M15 18l-6-6 6-6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
  ),
  arrow: (p) => (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" {...p}>
      <path d="M5 12h14M13 6l6 6-6 6" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
  ),
  share: (p) => (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" {...p}>
      <path d="M4 12v7a1 1 0 001 1h14a1 1 0 001-1v-7" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
      <path d="M12 16V4M8 8l4-4 4 4" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
  ),
  link: (p) => (
    <svg width="17" height="17" viewBox="0 0 24 24" fill="none" {...p}>
      <path d="M10 13a5 5 0 007 0l2-2a5 5 0 00-7-7l-1 1" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="M14 11a5 5 0 00-7 0l-2 2a5 5 0 007 7l1-1" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
  ),
  retry: (p) => (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" {...p}>
      <path d="M3 12a9 9 0 109-9 9 9 0 00-6.4 2.7L3 8" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="M3 4v4h4" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
  ),
};

Object.assign(window, { StatusBar, useScramble, useReveal, Icons });
