import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const COLORS = {
  Positive: '#10b981',
  Negative: '#f43f5e',
  Neutral: '#f59e0b',
};

const CustomTooltip = ({ active, payload }) => {
  if (!active || !payload?.length) return null;
  const { name, value } = payload[0];
  return (
    <div style={{
      background: 'rgba(15, 23, 42, 0.95)',
      border: '1px solid rgba(255,255,255,0.1)',
      borderRadius: '10px',
      padding: '10px 14px',
      fontSize: '0.85rem',
    }}>
      <div style={{ color: COLORS[name] || '#fff', fontWeight: 600 }}>{name}</div>
      <div style={{ color: '#94a3b8' }}>{value} comments</div>
    </div>
  );
};

export default function SentimentPieChart({ data }) {
  if (!data || data.length === 0) {
    return <div className="empty-state"><p>No data</p></div>;
  }

  return (
    <ResponsiveContainer width="100%" height={300}>
      <PieChart>
        <Pie
          data={data}
          cx="50%"
          cy="50%"
          innerRadius={65}
          outerRadius={100}
          paddingAngle={4}
          dataKey="value"
          nameKey="name"
          animationBegin={0}
          animationDuration={1200}
          stroke="none"
        >
          {data.map((entry, i) => (
            <Cell
              key={entry.name}
              fill={COLORS[entry.name] || '#64748b'}
              style={{ filter: `drop-shadow(0 0 6px ${COLORS[entry.name] || '#64748b'}40)` }}
            />
          ))}
        </Pie>
        <Tooltip content={<CustomTooltip />} />
        <Legend
          verticalAlign="bottom"
          height={36}
          formatter={(value) => (
            <span style={{ color: '#94a3b8', fontSize: '0.8rem' }}>{value}</span>
          )}
        />
      </PieChart>
    </ResponsiveContainer>
  );
}
