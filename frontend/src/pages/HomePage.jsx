import { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import FileUpload from '../components/FileUpload';
import { useUpload } from '../hooks/useUpload';
import { usePostStatus } from '../hooks/usePostStatus';
import { getPosts } from '../services/api';

export default function HomePage() {
  const navigate = useNavigate();
  const uploadMutation = useUpload();
  const [activePostId, setActivePostId] = useState(null);
  const [recentPosts, setRecentPosts] = useState([]);
  const [error, setError] = useState(null);

  const { data: statusData } = usePostStatus(activePostId);

  // Load recent uploads on mount
  useEffect(() => {
    getPosts().then(setRecentPosts).catch(() => {});
  }, []);

  // Navigate to dashboard when processing completes
  useEffect(() => {
    if (statusData?.status === 'done' && activePostId) {
      const timer = setTimeout(() => {
        navigate(`/posts/${activePostId}/dashboard`);
      }, 1000);
      return () => clearTimeout(timer);
    }
  }, [statusData, activePostId, navigate]);

  const handleUpload = async (file) => {
    setError(null);
    try {
      const result = await uploadMutation.mutateAsync(file);
      setActivePostId(result.post_id);
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="hero" style={{ position: 'relative', zIndex: 1 }}>
      <h1 className="hero-title">SafeComments AI</h1>
      <p className="hero-subtitle">
        AI-powered comment analysis for content creators.
        Upload your CSV and let our models detect sentiment, toxicity, and threats.
      </p>

      {!activePostId ? (
        <>
          <FileUpload onUpload={handleUpload} isLoading={uploadMutation.isPending} />

          {error && (
            <div style={{
              marginTop: 'var(--space-lg)',
              padding: 'var(--space-md) var(--space-xl)',
              background: 'var(--rose-glow)',
              border: '1px solid rgba(244, 63, 94, 0.3)',
              borderRadius: 'var(--radius-lg)',
              color: 'var(--rose)',
              fontSize: '0.9rem',
            }}>
              ⚠️ {error}
            </div>
          )}

          {uploadMutation.isSuccess && !activePostId && (
            <div style={{
              marginTop: 'var(--space-lg)',
              padding: 'var(--space-md) var(--space-xl)',
              background: 'var(--emerald-glow)',
              border: '1px solid rgba(16, 185, 129, 0.3)',
              borderRadius: 'var(--radius-lg)',
              color: 'var(--emerald)',
              fontSize: '0.9rem',
            }}>
              ✅ Upload complete!
            </div>
          )}
        </>
      ) : (
        <div className="processing-status glass-card" style={{ minWidth: '350px' }}>
          <div className="progress-ring">
            <div className="spinner" />
          </div>
          {statusData ? (
            <>
              <div className="progress-count">
                {statusData.analyzed} / {statusData.total}
              </div>
              <div className="progress-text">
                {statusData.status === 'done'
                  ? '✅ Analysis complete! Redirecting...'
                  : `Analyzing comments... (${statusData.status})`
                }
              </div>
            </>
          ) : (
            <div className="progress-text">Starting analysis...</div>
          )}
        </div>
      )}

      {recentPosts.length > 0 && !activePostId && (
        <div className="recent-uploads">
          <h3>📝 Recent Uploads</h3>
          {recentPosts.map((post) => (
            <Link
              key={post.post_id}
              to={`/posts/${post.post_id}/dashboard`}
              className="upload-item"
            >
              <div className="upload-info">
                <span className="upload-name">Post #{post.post_id}</span>
                <span className="upload-meta">
                  {post.total} comments • {post.analyzed} analyzed
                </span>
              </div>
              <div className={`status-dot ${post.status}`} />
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
