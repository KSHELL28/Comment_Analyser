import { useState } from 'react';
import { useParams } from 'react-router-dom';
import FilterBar from '../components/FilterBar';
import CommentsTable from '../components/CommentsTable';
import { useComments } from '../hooks/useComments';
import { usePostStatus } from '../hooks/usePostStatus';

export default function CommentsPage() {
  const { id: postId } = useParams();
  const [filters, setFilters] = useState({});
  const [sort, setSort] = useState('created_at_desc');

  const { data: statusData } = usePostStatus(postId);
  const { data, isLoading, error } = useComments({
    post_id: postId,
    ...filters,
    sort,
  });

  return (
    <div style={{ position: 'relative', zIndex: 1 }}>
      <div className="page-header">
        <h1>💬 Comments Explorer</h1>
        <p>
          Post #{postId}
          {statusData && ` • ${statusData.total} comments • ${statusData.analyzed} analyzed`}
          {statusData?.status === 'processing' && ' • ⏳ Still processing...'}
        </p>
      </div>

      <FilterBar filters={filters} onChange={setFilters} />

      {isLoading ? (
        <div className="empty-state">
          <div className="progress-ring" style={{ margin: '0 auto var(--space-lg)' }}>
            <div className="spinner" />
          </div>
          <p>Loading comments...</p>
        </div>
      ) : error ? (
        <div className="empty-state">
          <div className="empty-icon">⚠️</div>
          <p>{error.message}</p>
        </div>
      ) : (
        <>
          <div style={{
            marginBottom: 'var(--space-md)',
            fontSize: '0.85rem',
            color: 'var(--text-muted)',
          }}>
            Showing {data?.items?.length || 0} of {data?.total || 0} comments
          </div>
          <CommentsTable
            comments={data?.items || []}
            sort={sort}
            onSortChange={setSort}
          />
        </>
      )}
    </div>
  );
}
