import { NavLink, useLocation } from 'react-router-dom';

export default function Navbar() {
  const location = useLocation();
  // Extract post ID from URL if present
  const match = location.pathname.match(/\/posts\/(\d+)/);
  const postId = match ? match[1] : null;

  return (
    <nav className="sidebar">
      <div className="sidebar-logo">
        <div className="logo-icon">🛡️</div>
        <h1>SafeComments AI</h1>
      </div>

      <ul className="nav-links">
        <li>
          <NavLink to="/" end className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
            <span className="nav-icon">📤</span>
            Upload
          </NavLink>
        </li>

        {postId && (
          <>
            <li>
              <NavLink
                to={`/posts/${postId}/dashboard`}
                className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
              >
                <span className="nav-icon">📊</span>
                Dashboard
              </NavLink>
            </li>
            <li>
              <NavLink
                to={`/posts/${postId}/comments`}
                className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
              >
                <span className="nav-icon">💬</span>
                Comments
              </NavLink>
            </li>
          </>
        )}
      </ul>

      <div style={{ marginTop: 'auto', padding: 'var(--space-md) 0', borderTop: '1px solid var(--border-subtle)' }}>
        <p style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
          Powered by AI ✨
        </p>
      </div>
    </nav>
  );
}
