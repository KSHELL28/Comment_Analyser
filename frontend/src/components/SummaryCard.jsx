import { useState, useEffect } from 'react';

export default function SummaryCard({ icon, label, value, color = 'cyan', format = 'number' }) {
  const [displayed, setDisplayed] = useState(0);
  const numericValue = typeof value === 'number' ? value : 0;

  useEffect(() => {
    if (typeof value !== 'number') { setDisplayed(value); return; }
    const duration = 800;
    const steps = 30;
    const increment = numericValue / steps;
    let current = 0;
    const timer = setInterval(() => {
      current += increment;
      if (current >= numericValue) {
        setDisplayed(numericValue);
        clearInterval(timer);
      } else {
        setDisplayed(current);
      }
    }, duration / steps);
    return () => clearInterval(timer);
  }, [value, numericValue]);

  const colorMap = {
    cyan: { bg: 'var(--cyan-glow)', accent: 'var(--cyan)' },
    violet: { bg: 'var(--violet-glow)', accent: 'var(--violet)' },
    emerald: { bg: 'var(--emerald-glow)', accent: 'var(--emerald)' },
    rose: { bg: 'var(--rose-glow)', accent: 'var(--rose)' },
    amber: { bg: 'var(--amber-glow)', accent: 'var(--amber)' },
  };

  const c = colorMap[color] || colorMap.cyan;

  const formatValue = (val) => {
    if (typeof val === 'string') return val;
    if (format === 'percent') return `${Math.round(val)}%`;
    if (format === 'decimal') return val.toFixed(2);
    return Math.round(val).toString();
  };

  return (
    <div
      className="summary-card animate-fade-in"
      style={{ '--accent-color': c.accent, '--icon-bg': c.bg }}
    >
      <div className="card-icon">{icon}</div>
      <div className="card-label">{label}</div>
      <div className="card-value" style={{ color: c.accent }}>
        {formatValue(displayed)}
      </div>
    </div>
  );
}
