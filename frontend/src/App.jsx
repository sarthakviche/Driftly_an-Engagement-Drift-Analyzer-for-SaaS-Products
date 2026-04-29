import React from 'react';
import { BrowserRouter, Routes, Route, Link, useLocation } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import RiskMonitor from './pages/RiskMonitor';
import Features from './pages/Features';
import UserDetail from './pages/UserDetail';
import Auth from './pages/Auth';
import DatabasePreview from './pages/DatabasePreview';
import Prediction from './pages/Prediction';
import Ingestion from './pages/Ingestion';
import Simulator from './pages/Simulator';

const NAV = [
  { path: '/',        icon: 'dashboard',         label: 'Overview' },
  { path: '/risk',    icon: 'emergency',          label: 'Risk Monitor' },
  { path: '/features',icon: 'rocket_launch',      label: 'Features' },
  { path: '/prediction', icon: 'hub',             label: 'ML Model' },
  { path: '/ingest',  icon: 'upload_file',        label: 'Data Ingestion' },
  { path: '/simulator', icon: 'science',        label: 'Simulate' },
  { path: '/database-preview', icon: 'database',   label: 'Database' },
];

function Sidebar() {
  const location = useLocation();
  const isActive = (p) => location.pathname === p;
  return (
    <aside className="fixed left-0 top-0 h-full z-40 flex flex-col w-64"
      style={{ background: 'linear-gradient(180deg,#0f0f1a 0%,#0a0a14 100%)', borderRight: '1px solid rgba(99,102,241,0.12)' }}>
      {/* Logo */}
      <div className="px-6 py-7 flex items-center gap-3">
        <div style={{ width: 36, height: 36, borderRadius: 10, background: 'linear-gradient(135deg,#6366f1,#8b5cf6)', display:'flex',alignItems:'center',justifyContent:'center' }}>
          <span className="material-symbols-outlined text-white" style={{ fontSize: 20 }}>analytics</span>
        </div>
        <div>
          <div className="text-white font-black text-xl tracking-tight" style={{ fontFamily:'Inter,sans-serif' }}>Driftly</div>
          <div style={{ fontSize: 10, color: '#6366f1', letterSpacing: '0.12em', fontWeight: 600 }}>ANALYTICS</div>
        </div>
      </div>

      {/* Nav */}
      <nav className="flex-1 px-3 space-y-1 mt-2">
        {NAV.map(({ path, icon, label }) => (
          <Link key={path} to={path}
            className="flex items-center gap-3 px-4 py-3 rounded-xl transition-all"
            style={isActive(path)
              ? { background: 'linear-gradient(90deg,rgba(99,102,241,0.25),rgba(139,92,246,0.1))', color: '#fff', borderLeft: '3px solid #6366f1' }
              : { color: 'rgba(255,255,255,0.4)', borderLeft: '3px solid transparent' }}>
            <span className="material-symbols-outlined" style={{ fontSize: 20, color: isActive(path) ? '#6366f1' : 'inherit' }}>{icon}</span>
            <span style={{ fontFamily: 'Inter,sans-serif', fontWeight: 600, fontSize: 14 }}>{label}</span>
          </Link>
        ))}
      </nav>

      {/* Status */}
      <div className="mx-4 mb-6 p-4 rounded-xl" style={{ background: 'rgba(99,102,241,0.08)', border: '1px solid rgba(99,102,241,0.2)' }}>
        <div className="flex items-center gap-2 mb-2">
          <div style={{ width: 8, height: 8, borderRadius: '50%', background: '#22c55e', boxShadow: '0 0 6px #22c55e' }} />
          <span style={{ color: '#22c55e', fontWeight: 700, fontSize: 12, fontFamily:'Inter,sans-serif' }}>LIVE</span>
        </div>
        <div style={{ color: 'rgba(255,255,255,0.5)', fontSize: 11, fontFamily:'Inter,sans-serif' }}>Real-time analytics engine active</div>
      </div>
    </aside>
  );
}

function Topbar({ title }) {
  return (
    <header className="fixed top-0 right-0 z-30 flex items-center justify-between px-8 h-16"
      style={{ left: 256, background: 'rgba(8,8,20,0.85)', backdropFilter: 'blur(20px)', borderBottom: '1px solid rgba(99,102,241,0.1)' }}>
      <h1 style={{ color: '#fff', fontWeight: 800, fontSize: 20, fontFamily: 'Inter,sans-serif', letterSpacing: '-0.02em' }}>{title}</h1>
      <div className="flex items-center gap-4">
        <div style={{ background: 'rgba(99,102,241,0.1)', border:'1px solid rgba(99,102,241,0.2)', borderRadius: 20, padding: '6px 16px', display:'flex', alignItems:'center', gap: 8 }}>
          <span className="material-symbols-outlined" style={{ fontSize: 16, color: '#6366f1' }}>calendar_today</span>
          <span style={{ color: 'rgba(255,255,255,0.6)', fontSize: 13, fontFamily:'Inter,sans-serif' }}>Last 6 Weeks</span>
        </div>
        <button onClick={() => {
          localStorage.removeItem('token');
          window.location.reload();
        }} style={{ border: 'none', background: 'transparent', cursor: 'pointer' }}>
          <div style={{ width: 36, height: 36, borderRadius: '50%', background: 'linear-gradient(135deg,#6366f1,#8b5cf6)', display:'flex', alignItems:'center', justifyContent:'center' }}>
            <span className="material-symbols-outlined text-white" style={{ fontSize: 18 }}>logout</span>
          </div>
        </button>
      </div>
    </header>
  );
}

export function Layout({ children, title }) {
  return (
    <div style={{ minHeight: '100vh', background: '#080814' }}>
      <Sidebar />
      <main style={{ marginLeft: 256 }}>
        <Topbar title={title} />
        <div style={{ paddingTop: 64 }}>
          {children}
        </div>
      </main>
    </div>
  );
}

export default function App() {
  const [token, setToken] = React.useState(localStorage.getItem('token'));

  if (!token) {
    return <Auth setToken={setToken} />;
  }

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/"         element={<Layout title="Overview"><Dashboard /></Layout>} />
        <Route path="/risk"     element={<Layout title="Risk Monitor"><RiskMonitor /></Layout>} />
        <Route path="/features" element={<Layout title="Feature Adoption"><Features /></Layout>} />
        <Route path="/prediction" element={<Layout title="ML Prediction"><Prediction /></Layout>} />
        <Route path="/ingest" element={<Layout title="Data Ingestion"><Ingestion /></Layout>} />
        <Route path="/simulator" element={<Layout title="Data Simulation"><Simulator /></Layout>} />
        <Route path="/users/:id" element={<Layout title="User Detail"><UserDetail /></Layout>} />
        <Route path="/database-preview" element={<Layout title="Database Preview"><DatabasePreview /></Layout>} />
      </Routes>
    </BrowserRouter>
  );
}
