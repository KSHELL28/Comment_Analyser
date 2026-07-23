import StatusBadge from './StatusBadge';

export default function CommentsTable({ comments, sort, onSortChange }) {
  const handleSort = (field) => {
    if (sort === `${field}_desc`) {
      onSortChange(`${field}_asc`);
    } else {
      onSortChange(`${field}_desc`);
    }
  };

  const getSortIcon = (field) => {
    if (sort === `${field}_asc`) return ' ↑';
    if (sort === `${field}_desc`) return ' ↓';
    return '';
  };

  const getToxicityLevel = (score) => {
    if (score >= 0.7) return 'high';
    if (score >= 0.3) return 'medium';
    return 'low';
  };

  return (
    <div className="comments-table-wrapper">
      <table className="comments-table" id="comments-table">
        <thead>
          <tr>
            <th onClick={() => handleSort('username')} className={sort?.startsWith('username') ? 'sorted' : ''}>
              Username<span className="sort-icon">{getSortIcon('username')}</span>
            </th>
            <th>Comment</th>
            <th>Sentiment</th>
            <th onClick={() => handleSort('toxicity')} className={sort?.startsWith('toxicity') ? 'sorted' : ''}>
              Toxicity<span className="sort-icon">{getSortIcon('toxicity')}</span>
            </th>
            <th>Severity</th>
            <th>Category</th>
            <th>Confidence</th>
            <th>Language</th>
          </tr>
        </thead>
        <tbody>
          {comments.map((c, i) => (
            <tr key={c.id} style={{ animationDelay: `${i * 30}ms` }} className="animate-fade-in">
              <td style={{ fontWeight: 500, color: 'var(--text-primary)' }}>{c.username}</td>
              <td><div className="comment-text" title={c.comment}>{c.comment}</div></td>
              <td><StatusBadge type="sentiment" value={c.sentiment} /></td>
              <td>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <div className="toxicity-bar">
                    <div
                      className={`fill ${getToxicityLevel(c.toxicity_score || 0)}`}
                      style={{ width: `${(c.toxicity_score || 0) * 100}%` }}
                    />
                  </div>
                  <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                    {(c.toxicity_score || 0).toFixed(2)}
                  </span>
                </div>
              </td>
              <td><StatusBadge type="severity" value={c.severity} /></td>
              <td><StatusBadge type="category" value={c.category} /></td>
              <td style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                {c.sentiment_confidence ? `${(c.sentiment_confidence * 100).toFixed(0)}%` : '-'}
              </td>
              <td style={{ fontSize: '0.8rem', textTransform: 'capitalize' }}>{c.language || '-'}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {comments.length === 0 && (
        <div className="empty-state">
          <div className="empty-icon">🔍</div>
          <p>No comments match your filters</p>
        </div>
      )}
    </div>
  );
}
