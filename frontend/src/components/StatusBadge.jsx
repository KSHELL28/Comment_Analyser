export default function StatusBadge({ type, value }) {
  if (!value) return <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>-</span>;

  const getBadgeClass = () => {
    if (type === 'sentiment') {
      return `badge badge-${value}`;
    }
    if (type === 'severity') {
      return `badge badge-${value}`;
    }
    return 'badge';
  };

  const getCategoryStyle = () => {
    if (type === 'category' && value !== 'none') {
      return {
        background: 'rgba(139, 92, 246, 0.1)',
        color: 'var(--violet)',
      };
    }
    if (type === 'category' && value === 'none') {
      return {
        background: 'rgba(100, 116, 139, 0.1)',
        color: 'var(--text-muted)',
      };
    }
    return {};
  };

  return (
    <span className={getBadgeClass()} style={getCategoryStyle()}>
      {value.replace('_', ' ')}
    </span>
  );
}
