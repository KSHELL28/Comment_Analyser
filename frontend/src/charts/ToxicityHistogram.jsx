import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';

// Gradient from green (safe) to red (toxic)
const BUCKET_COLORS = [
  '#10b981', '#22c55e', '#84cc16', '#eab308',
  '#f59e0b', '#f97316', '#ef4444', '#dc2626',
  '#b91c1c', '#991b1b',
];

const CustomTooltip = ({ active, payload }) => {
  if (!active || !payload?.length) return null;
  const { range, count } = payload[0].payload;
  return (
    <div style={{
      background: 'rgba(15, 23, 42, 0.95)',
      border: '1px solid rgba(255,255,255,0.1)',
      borderRadius: '10px',
      padding: '10px 14px',
      fontSize: '0.85rem',
    }}>
      <div style={{ fontWeight: 600, color: '#e2e8f0' }}>Score: {range}</div>
      <div style={{ color: '#94a3b8' }}>{count} comments</div>
    </div>
  );
};

export default function ToxicityHistogram({ data }) {
  if (!data || data.length === 0) {
    return <div className="empty-state"><p>No data</p></div>;
  }

  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={data} margin={{ top: 10, right: 10, bottom: 20, left: 0 }}>
        <XAxis
          dataKey="range"
          tick={{ fill: '#64748b', fontSize: 10 }}
          axisLine={{ stroke: 'rgba(255,255,255,0.06)' }}
          tickLine={false}
          angle={-30}
          textAnchor="end"
          height={50}
        />
        <YAxis
          tick={{ fill: '#64748b', fontSize: 11 }}
          axisLine={false}
          tickLine={false}
          allowDecimals={false}
        />
        <Tooltip content={<CustomTooltip />} cursor={{ fill: 'rgba(255,255,255,0.03)' }} />
        <Bar
          dataKey="count"
          radius={[4, 4, 0, 0]}
          animationDuration={1200}
        >
          {data.map((_, i) => (
            <Cell
              key={i}
              fill={BUCKET_COLORS[i] || '#64748b'}
              style={{ filter: `drop-shadow(0 2px 4px ${BUCKET_COLORS[i]}30)` }}
            />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
