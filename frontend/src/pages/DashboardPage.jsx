import { useParams, Link } from 'react-router-dom';
import { useDashboard } from '../hooks/useDashboard';
import { usePostStatus } from '../hooks/usePostStatus';
import SummaryCard from '../components/SummaryCard';
import SentimentPieChart from '../charts/SentimentPieChart';
import CategoryBarChart from '../charts/CategoryBarChart';
import ToxicityHistogram from '../charts/ToxicityHistogram';

export default function DashboardPage() {
  const { id: postId } = useParams();
  const { data: statusData } = usePostStatus(postId);
  const { data, isLoading, error } = useDashboard(postId);

  if (isLoading) {
    return (
      <div className="empty-state" style={{ position: 'relative', zIndex: 1 }}>
        <div className="progress-ring" style={{ margin: '0 auto var(--space-lg)' }}>
          <div className="spinner" />
        </div>
        <p>Loading dashboard...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="empty-state" style={{ position: 'relative', zIndex: 1 }}>
        <div className="empty-icon">⚠️</div>
        <p>{error.message}</p>
      </div>
    );
  }

  if (!data) return null;

  return (
    <div style={{ position: 'relative', zIndex: 1 }}>
      <div className="page-header">
        <h1>📊 Analytics Dashboard</h1>
        <p>
          Post #{postId}
          {statusData && ` • ${statusData.total} comments`}
          {statusData?.status === 'processing' && ' • ⏳ Still processing...'}
        </p>
      </div>

      {/* Summary Cards */}
      <div className="summary-cards">
        <SummaryCard icon="💬" label="Total Comments" value={data.total_comments} color="cyan" />
        <SummaryCard icon="😊" label="Positive" value={data.positive_pct} color="emerald" format="percent" />
        <SummaryCard icon="😡" label="Negative" value={data.negative_pct} color="rose" format="percent" />
        <SummaryCard icon="😐" label="Neutral" value={data.neutral_pct} color="amber" format="percent" />
        <SummaryCard icon="☢️" label="Avg Toxicity" value={data.avg_toxicity} color="violet" format="decimal" />
        <SummaryCard
          icon="🚨"
          label="Most Toxic"
          value={data.most_toxic_comment_id ? `#${data.most_toxic_comment_id}` : 'N/A'}
          color="rose"
        />
        <SummaryCard icon="🏷️" label="Top Category" value={data.most_frequent_category} color="violet" />
        <SummaryCard icon="⚠️" label="Threats" value={data.threat_count} color="rose" />
        <SummaryCard icon="🚫" label="Spam" value={data.spam_count} color="amber" />
        <SummaryCard icon="👊" label="Bullying" value={data.bullying_count} color="rose" />
      </div>

      {/* AI Summary */}
      <div className="ai-summary">
        <h3>✨ AI Summary</h3>
        <p>{data.summary}</p>
      </div>

      {/* Charts */}
      <div className="charts-grid">
        <div className="chart-card">
          <h3>Sentiment Distribution</h3>
          <SentimentPieChart data={data.sentiment_distribution || []} />
        </div>
        <div className="chart-card">
          <h3>Category Breakdown</h3>
          <CategoryBarChart data={data.category_counts || []} />
        </div>
        <div className="chart-card">
          <h3>Toxicity Distribution</h3>
          <ToxicityHistogram data={data.toxicity_histogram || []} />
        </div>
      </div>

      {/* Link to comments */}
      <div style={{ textAlign: 'center', marginTop: 'var(--space-lg)' }}>
        <Link
          to={`/posts/${postId}/comments`}
          style={{
            display: 'inline-block',
            padding: 'var(--space-sm) var(--space-xl)',
            background: 'linear-gradient(135deg, var(--cyan), var(--violet))',
            color: 'white',
            borderRadius: 'var(--radius-full)',
            fontWeight: 600,
            fontSize: '0.9rem',
            textDecoration: 'none',
            boxShadow: '0 4px 15px rgba(6, 182, 212, 0.3)',
            transition: 'all 150ms ease',
          }}
        >
          💬 View All Comments
        </Link>
      </div>
    </div>
  );
}
