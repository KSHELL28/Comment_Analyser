import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';

const CATEGORY_COLORS = {
  threat: '#ef4444',
  insult: '#f97316',
  obscene: '#f59e0b',
  identity_attack: '#a855f7',
  severe_toxicity: '#ec4899',
  none: '#64748b',
};

const CustomTooltip = ({ active, payload }) => {
  if (!active || !payload?.length) return null;
  const { name, count } = payload[0].payload;
  return (
    <div style={{
      background: 'rgba(15, 23, 42, 0.95)',
      border: '1px solid rgba(255,255,255,0.1)',
      borderRadius: '10px',
      padding: '10px 14px',
      fontSize: '0.85rem',
    }}>
      <div style={{ fontWeight: 600, textTransform: 'capitalize', color: '#e2e8f0' }}>
        {name?.replace('_', ' ')}
      </div>
      <div style={{ color: '#94a3b8' }}>{count} comments</div>
    </div>
  );
};

export default function CategoryBarChart({ data }) {
  if (!data || data.length === 0) {
    return <div className="empty-state"><p>No data</p></div>;
  }

  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={data} margin={{ top: 10, right: 10, bottom: 20, left: 0 }}>
        <XAxis
          dataKey="name"
          tick={{ fill: '#64748b', fontSize: 11 }}
          tickFormatter={(v) => v?.replace('_', ' ')}
          axisLine={{ stroke: 'rgba(255,255,255,0.06)' }}
          tickLine={false}
        />
        <YAxis
          tick={{ fill: '#64748b', fontSize: 11 }}
          axisLine={false}
          tickLine={false}
        />
        <Tooltip content={<CustomTooltip />} cursor={{ fill: 'rgba(255,255,255,0.03)' }} />
        <Bar
          dataKey="count"
          radius={[6, 6, 0, 0]}
          animationDuration={1200}
        >
          {data.map((entry) => (
            <Cell
              key={entry.name}
              fill={CATEGORY_COLORS[entry.name] || '#64748b'}
              style={{ filter: `drop-shadow(0 2px 4px ${CATEGORY_COLORS[entry.name] || '#64748b'}30)` }}
            />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
