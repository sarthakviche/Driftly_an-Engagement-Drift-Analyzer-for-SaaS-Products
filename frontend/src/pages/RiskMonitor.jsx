import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Link } from 'react-router-dom';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell
} from 'recharts';

const API = 'http://127.0.0.1:8000';
const C = { indigo: '#6366f1', emerald: '#10b981', amber: '#f59e0b', rose: '#f43f5e', card: 'rgba(255,255,255,0.03)', border: 'rgba(99,102,241,0.15)' };

const RISK_CONFIG = {
  ACTIVE:    { color: C.emerald, bg: 'rgba(16,185,129,0.12)', label: 'Active',   icon: 'check_circle' },
  DECLINING: { color: C.amber,   bg: 'rgba(245,158,11,0.12)', label: 'Declining',icon: 'trending_down' },
  AT_RISK:   { color: C.rose,    bg: 'rgba(244,63,94,0.12)',   label: 'At Risk',  icon: 'emergency' },
};

const tooltipStyle = { background: '#1a1a2e', border: '1px solid rgba(99,102,241,0.3)', borderRadius: 10, color: '#fff', fontFamily: 'Inter,sans-serif', fontSize: 12 };

function Badge({ level }) {
  const cfg = RISK_CONFIG[level] || RISK_CONFIG.ACTIVE;
  return (
    <span style={{ display: 'inline-flex', alignItems: 'center', gap: 5, background: cfg.bg, color: cfg.color, border: `1px solid ${cfg.color}40`, padding: '4px 10px', borderRadius: 20, fontSize: 12, fontWeight: 700, fontFamily: 'Inter,sans-serif' }}>
      <span className="material-symbols-outlined" style={{ fontSize: 13 }}>{cfg.icon}</span>
      {cfg.label}
    </span>
  );
}

function ScoreBar({ value, max = 20 }) {
  const pct = Math.min(100, (value / max) * 100);
  const color = pct > 60 ? C.emerald : pct > 30 ? C.amber : C.rose;
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
      <div style={{ flex: 1, height: 6, background: 'rgba(255,255,255,0.08)', borderRadius: 3, overflow: 'hidden' }}>
        <div style={{ width: `${pct}%`, height: '100%', background: color, borderRadius: 3, transition: 'width 0.6s ease' }} />
      </div>
      <span style={{ color: '#fff', fontWeight: 700, fontSize: 13, width: 36, textAlign: 'right', fontFamily: 'Inter,sans-serif' }}>{value.toFixed(1)}</span>
    </div>
  );
}

export default function RiskMonitor() {
  const [users, setUsers] = useState([]);
  const [filter, setFilter] = useState('ALL');
  const [search, setSearch] = useState('');
  const [sort, setSort] = useState({ key: 'drift_score', dir: 'asc' });
  const [topDrifters, setTopDrifters] = useState([]);

  useEffect(() => {
    axios.get(`${API}/users/risk`).then(r => {
      setUsers(r.data);
      const sorted = [...r.data].sort((a, b) => a.drift_score - b.drift_score).slice(0, 6);
      setTopDrifters(sorted);
    }).catch(() => {});
  }, []);

  const filtered = users
    .filter(u => filter === 'ALL' || u.risk_level === filter)
    .filter(u => !search || String(u.user_id).includes(search))
    .sort((a, b) => sort.dir === 'asc' ? a[sort.key] - b[sort.key] : b[sort.key] - a[sort.key]);

  const counts = { ALL: users.length, ACTIVE: 0, DECLINING: 0, AT_RISK: 0 };
  users.forEach(u => { counts[u.risk_level] = (counts[u.risk_level] || 0) + 1; });

  const TABS = ['ALL', 'ACTIVE', 'DECLINING', 'AT_RISK'];

  const handleSort = (key) => {
    setSort(s => ({ key, dir: s.key === key && s.dir === 'asc' ? 'desc' : 'asc' }));
  };

  return (
    <div style={{ padding: 32, fontFamily: 'Inter,sans-serif', display: 'flex', flexDirection: 'column', gap: 24 }}>
      {/* Summary Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4,1fr)', gap: 16 }}>
        {[
          { label: 'Total Monitored', value: users.length, color: C.indigo, icon: 'group' },
          { label: 'Active',          value: counts.ACTIVE,   color: C.emerald, icon: 'check_circle' },
          { label: 'Declining',       value: counts.DECLINING, color: C.amber,  icon: 'trending_down' },
          { label: 'At Risk',         value: counts.AT_RISK,  color: C.rose,    icon: 'emergency' },
        ].map(c => (
          <div key={c.label} style={{ background: C.card, border: `1px solid ${C.border}`, borderRadius: 16, padding: '20px 24px', display: 'flex', alignItems: 'center', gap: 16, backdropFilter: 'blur(10px)' }}>
            <div style={{ background: `${c.color}20`, border: `1px solid ${c.color}40`, borderRadius: 12, padding: 10 }}>
              <span className="material-symbols-outlined" style={{ fontSize: 22, color: c.color }}>{c.icon}</span>
            </div>
            <div>
              <div style={{ color: 'rgba(255,255,255,0.4)', fontSize: 12, fontWeight: 600, letterSpacing: '0.06em', textTransform: 'uppercase' }}>{c.label}</div>
              <div style={{ color: '#fff', fontSize: 28, fontWeight: 800, letterSpacing: '-0.03em' }}>{c.value}</div>
            </div>
          </div>
        ))}
      </div>

      {/* Top Drifters Chart */}
      {topDrifters.length > 0 && (
        <div style={{ background: C.card, border: `1px solid ${C.border}`, borderRadius: 16, padding: 24, backdropFilter: 'blur(10px)' }}>
          <div style={{ color: '#fff', fontWeight: 700, fontSize: 15, marginBottom: 4 }}>Most At-Risk Users</div>
          <div style={{ color: 'rgba(255,255,255,0.35)', fontSize: 12, marginBottom: 20 }}>Users with highest negative drift (lowest scores first)</div>
          <div style={{ height: 180 }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={topDrifters.map(u => ({ name: `User ${u.user_id}`, drift: parseFloat((u.drift_score * 100).toFixed(1)) }))}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis dataKey="name" tick={{ fill: 'rgba(255,255,255,0.4)', fontSize: 11 }} />
                <YAxis tick={{ fill: 'rgba(255,255,255,0.35)', fontSize: 11 }} unit="%" />
                <Tooltip contentStyle={tooltipStyle} formatter={v => [`${v}%`, 'Drift Score']} />
                <Bar dataKey="drift" radius={[4,4,0,0]}>
                  {topDrifters.map((_, i) => <Cell key={i} fill={C.rose} />)}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* Filters + Table */}
      <div style={{ background: C.card, border: `1px solid ${C.border}`, borderRadius: 16, backdropFilter: 'blur(10px)', overflow: 'hidden' }}>
        {/* Toolbar */}
        <div style={{ padding: '16px 24px', borderBottom: `1px solid ${C.border}`, display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 12 }}>
          <div style={{ display: 'flex', gap: 8 }}>
            {TABS.map(t => (
              <button key={t} onClick={() => setFilter(t)}
                style={{ padding: '6px 16px', borderRadius: 20, border: filter === t ? `1px solid ${C.indigo}` : '1px solid rgba(255,255,255,0.1)', background: filter === t ? 'rgba(99,102,241,0.2)' : 'transparent', color: filter === t ? '#fff' : 'rgba(255,255,255,0.4)', fontSize: 12, fontWeight: 600, cursor: 'pointer', fontFamily: 'Inter,sans-serif', display:'flex', gap:6, alignItems:'center' }}>
                {t === 'ALL' ? 'All' : t === 'AT_RISK' ? 'At Risk' : t.charAt(0) + t.slice(1).toLowerCase()}
                <span style={{ background: filter === t ? C.indigo : 'rgba(255,255,255,0.1)', color: '#fff', borderRadius: 10, padding: '1px 7px', fontSize: 11 }}>{counts[t]}</span>
              </button>
            ))}
          </div>
          <div style={{ background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 20, padding: '6px 16px', display: 'flex', alignItems: 'center', gap: 8 }}>
            <span className="material-symbols-outlined" style={{ fontSize: 16, color: 'rgba(255,255,255,0.4)' }}>search</span>
            <input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search user ID…" style={{ background: 'transparent', border: 'none', outline: 'none', color: '#fff', fontSize: 13, fontFamily: 'Inter,sans-serif', width: 140 }} />
          </div>
        </div>

        {/* Table */}
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
              <tr style={{ borderBottom: `1px solid ${C.border}` }}>
                {[
                  { label: 'User', key: 'user_id' },
                  { label: 'Risk Level', key: 'risk_level' },
                  { label: 'Eng. Score', key: 'engagement_score' },
                  { label: 'Drift', key: 'drift_score' },
                  { label: 'Sessions', key: 'session_count' },
                  { label: 'Events', key: 'event_count' },
                  { label: 'Avg Duration', key: 'avg_duration_mins' },
                  { label: 'Last Active', key: null },
                  { label: '', key: null },
                ].map(col => (
                  <th key={col.label} onClick={col.key ? () => handleSort(col.key) : undefined}
                    style={{ textAlign: 'left', padding: '12px 20px', color: 'rgba(255,255,255,0.4)', fontSize: 11, fontWeight: 700, letterSpacing: '0.08em', textTransform: 'uppercase', cursor: col.key ? 'pointer' : 'default', userSelect: 'none' }}>
                    <span style={{ display:'flex',alignItems:'center',gap:4 }}>
                      {col.label}
                      {col.key && sort.key === col.key && <span className="material-symbols-outlined" style={{ fontSize: 14 }}>{sort.dir === 'asc' ? 'arrow_upward' : 'arrow_downward'}</span>}
                    </span>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {filtered.slice(0, 50).map((u, i) => (
                <tr key={u.user_id} style={{ borderBottom: `1px solid rgba(255,255,255,0.04)`, transition: 'background 0.15s' }}
                  onMouseEnter={e => e.currentTarget.style.background = 'rgba(99,102,241,0.05)'}
                  onMouseLeave={e => e.currentTarget.style.background = 'transparent'}>
                  <td style={{ padding: '14px 20px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                      <div style={{ width: 32, height: 32, borderRadius: '50%', background: `hsl(${(u.user_id * 37) % 360},60%,40%)`, display:'flex',alignItems:'center',justifyContent:'center', fontSize: 12, fontWeight: 700, color: '#fff', fontFamily:'Inter,sans-serif' }}>
                        {u.user_id}
                      </div>
                      <span style={{ color: '#fff', fontWeight: 600, fontSize: 13, fontFamily: 'Inter,sans-serif' }}>User #{u.user_id}</span>
                    </div>
                  </td>
                  <td style={{ padding: '14px 20px' }}><Badge level={u.risk_level} /></td>
                  <td style={{ padding: '14px 20px', width: 160 }}><ScoreBar value={u.engagement_score} /></td>
                  <td style={{ padding: '14px 20px' }}>
                    <span style={{ color: u.drift_score >= 0 ? C.emerald : u.drift_score >= -0.3 ? C.amber : C.rose, fontWeight: 700, fontSize: 13, fontFamily: 'Inter,sans-serif' }}>
                      {u.drift_score >= 0 ? '+' : ''}{(u.drift_score * 100).toFixed(1)}%
                    </span>
                  </td>
                  <td style={{ padding: '14px 20px', color: 'rgba(255,255,255,0.7)', fontSize: 13 }}>{u.session_count}</td>
                  <td style={{ padding: '14px 20px', color: 'rgba(255,255,255,0.7)', fontSize: 13 }}>{u.event_count}</td>
                  <td style={{ padding: '14px 20px', color: 'rgba(255,255,255,0.7)', fontSize: 13 }}>{u.avg_duration_mins}m</td>
                  <td style={{ padding: '14px 20px', color: 'rgba(255,255,255,0.35)', fontSize: 12 }}>
                    {u.last_active ? new Date(u.last_active).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }) : '—'}
                  </td>
                  <td style={{ padding: '14px 20px' }}>
                    <Link to={`/users/${u.user_id}`} style={{ background: 'rgba(99,102,241,0.15)', border: '1px solid rgba(99,102,241,0.3)', color: '#818cf8', borderRadius: 8, padding: '5px 12px', fontSize: 12, fontWeight: 600, textDecoration: 'none', display:'inline-block', fontFamily:'Inter,sans-serif', transition:'all 0.15s' }}>
                      View →
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {filtered.length === 0 && (
            <div style={{ padding: 48, textAlign: 'center', color: 'rgba(255,255,255,0.3)', fontFamily: 'Inter,sans-serif' }}>
              No users match the selected filter.
            </div>
          )}
        </div>
        <div style={{ padding: '12px 24px', borderTop: `1px solid ${C.border}`, color: 'rgba(255,255,255,0.3)', fontSize: 12, fontFamily: 'Inter,sans-serif' }}>
          Showing {Math.min(50, filtered.length)} of {filtered.length} users
        </div>
      </div>
    </div>
  );
}
