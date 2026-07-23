import { Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import HomePage from './pages/HomePage';
import CommentsPage from './pages/CommentsPage';
import DashboardPage from './pages/DashboardPage';

export default function App() {
  return (
    <div className="app-layout">
      <Navbar />
      <main className="main-content">
        <div className="bg-shapes">
          <div className="bg-shape bg-shape-1" />
          <div className="bg-shape bg-shape-2" />
          <div className="bg-shape bg-shape-3" />
        </div>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/posts/:id/comments" element={<CommentsPage />} />
          <Route path="/posts/:id/dashboard" element={<DashboardPage />} />
        </Routes>
      </main>
    </div>
  );
}
