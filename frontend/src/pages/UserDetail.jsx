import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import axios from 'axios';
import {
  AreaChart, Area, BarChart, Bar,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer
} from 'recharts';

const API = 'http://127.0.0.1:8000';
const C = { indigo: '#6366f1', emerald: '#10b981', amber: '#f59e0b', rose: '#f43f5e', violet: '#8b5cf6', card: 'rgba(255,255,255,0.03)', border: 'rgba(99,102,241,0.15)' };
const tooltipStyle = { background: '#1a1a2e', border: '1px solid rgba(99,102,241,0.3)', borderRadius: 10, color: '#fff', fontFamily: 'Inter,sans-serif', fontSize: 12 };

const RISK_CONFIG = {
  ACTIVE:    { color: C.emerald, label: 'Active',    icon: 'check_circle' },
  DECLINING: { color: C.amber,   label: 'Declining', icon: 'trending_down' },
  AT_RISK:   { color: C.rose,    label: 'At Risk',   icon: 'emergency' },
  UNKNOWN:   { color: '#64748b', label: 'Unknown',   icon: 'help' },
};

export default function UserDetail() {
  const { id } = useParams();
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [explanation, setExplanation] = useState(null);

  useEffect(() => {
    axios.get(`${API}/users/${id}`).then(r => { setUser(r.data); setLoading(false); }).catch(() => setLoading(false));
  }, [id]);

  if (loading) return (
    <div style={{ height: '80vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ width: 48, height: 48, border: '3px solid rgba(99,102,241,0.3)', borderTop: '3px solid #6366f1', borderRadius: '50%', animation: 'spin 1s linear infinite' }} />
      <style>{`@keyframes spin{to{transform:rotate(360deg)}}`}</style>
    </div>
  );

  if (!user) return (
    <div style={{ padding: 32, color: 'rgba(255,255,255,0.4)', fontFamily: 'Inter,sans-serif', textAlign: 'center' }}>
      User not found. <Link to="/risk" style={{ color: C.indigo }}>← Back</Link>
    </div>
  );

  const riskCfg = RISK_CONFIG[user.risk_level] || RISK_CONFIG.UNKNOWN;

  return (
    <div style={{ padding: 32, fontFamily: 'Inter,sans-serif', display: 'flex', flexDirection: 'column', gap: 24, maxWidth: 1100, margin: '0 auto', width: '100%' }}>
      <style>{`@keyframes spin{to{transform:rotate(360deg)}}`}</style>

      {/* Header */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 20 }}>
        <Link to="/risk" style={{ color: 'rgba(255,255,255,0.4)', textDecoration: 'none', display: 'flex', alignItems: 'center', gap: 6, fontSize: 13 }}>
          <span className="material-symbols-outlined" style={{ fontSize: 18 }}>arrow_back</span> Back
        </Link>
        <div style={{ width: 56, height: 56, borderRadius: '50%', background: `hsl(${(user.user_id * 37) % 360},60%,40%)`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 20, fontWeight: 800, color: '#fff' }}>
          {user.user_id}
        </div>
        <div>
          <div style={{ color: '#fff', fontWeight: 800, fontSize: 22, letterSpacing: '-0.02em' }}>User #{user.user_id}</div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginTop: 4 }}>
            <span className="material-symbols-outlined" style={{ fontSize: 14, color: riskCfg.color }}>{riskCfg.icon}</span>
            <span style={{ color: riskCfg.color, fontSize: 13, fontWeight: 700 }}>{riskCfg.label}</span>
            <span style={{ color: 'rgba(255,255,255,0.25)', fontSize: 13 }}>·</span>
            <span style={{ color: 'rgba(255,255,255,0.4)', fontSize: 13 }}>Drift: {user.drift_score >= 0 ? '+' : ''}{(user.drift_score * 100).toFixed(1)}%</span>
            <span style={{ color: 'rgba(255,255,255,0.25)', fontSize: 13 }}>·</span>
            <span style={{ color: 'rgba(255,255,255,0.85)', fontSize: 13, fontWeight: 800 }}>{((user.churn_probability||0)*100).toFixed(1)}% churn</span>
          </div>
        </div>
      </div>

      {/* Charts */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
        <div style={{ background: C.card, border: `1px solid ${C.border}`, borderRadius: 16, padding: 24, backdropFilter: 'blur(10px)' }}>
          <div style={{ color: '#fff', fontWeight: 700, fontSize: 15, marginBottom: 4 }}>Engagement Score Trend</div>
          <div style={{ color: 'rgba(255,255,255,0.35)', fontSize: 12, marginBottom: 16 }}>Weekly engagement score over time</div>
          <div style={{ height: 200 }}>
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={user.engagement_trend}>
                <defs>
                  <linearGradient id="ug" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%"   stopColor={riskCfg.color} stopOpacity={0.4} />
                    <stop offset="100%" stopColor={riskCfg.color} stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis dataKey="week" tick={{ fill: 'rgba(255,255,255,0.35)', fontSize: 10 }} tickFormatter={w => w.slice(5)} />
                <YAxis tick={{ fill: 'rgba(255,255,255,0.35)', fontSize: 10 }} />
                <Tooltip contentStyle={tooltipStyle} />
                <Area type="monotone" dataKey="score" name="Score" stroke={riskCfg.color} fill="url(#ug)" strokeWidth={2.5} dot={{ fill: riskCfg.color, r: 4 }} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div style={{ background: C.card, border: `1px solid ${C.border}`, borderRadius: 16, padding: 24, backdropFilter: 'blur(10px)' }}>
          <div style={{ color: '#fff', fontWeight: 700, fontSize: 15, marginBottom: 4 }}>Sessions & Events Per Week</div>
          <div style={{ color: 'rgba(255,255,255,0.35)', fontSize: 12, marginBottom: 16 }}>Activity volume over time</div>
          <div style={{ height: 200 }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={user.engagement_trend}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis dataKey="week" tick={{ fill: 'rgba(255,255,255,0.35)', fontSize: 10 }} tickFormatter={w => w.slice(5)} />
                <YAxis tick={{ fill: 'rgba(255,255,255,0.35)', fontSize: 10 }} />
                <Tooltip contentStyle={tooltipStyle} />
                <Bar dataKey="sessions" name="Sessions" fill={C.indigo} radius={[4,4,0,0]} />
                <Bar dataKey="events"   name="Events"   fill={C.violet} radius={[4,4,0,0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Recent Events */}
      <div style={{ background: C.card, border: `1px solid ${C.border}`, borderRadius: 16, padding: 24, backdropFilter: 'blur(10px)' }}>
        <div style={{ color: '#fff', fontWeight: 700, fontSize: 15, marginBottom: 4 }}>Recent Events</div>
        <div style={{ color: 'rgba(255,255,255,0.35)', fontSize: 12, marginBottom: 20 }}>Last 50 recorded events</div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 8, maxHeight: 360, overflowY: 'auto' }}>
          {user.recent_events.map((e, i) => (
            <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 14, padding: '10px 14px', borderRadius: 10, background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.05)' }}>
              <div style={{ background: 'rgba(99,102,241,0.12)', border: '1px solid rgba(99,102,241,0.2)', borderRadius: 8, padding: '5px 8px' }}>
                <span className="material-symbols-outlined" style={{ fontSize: 15, color: C.indigo }}>
                  {e.event_type === 'login' ? 'login' : e.event_type === 'logout' ? 'logout' : e.event_type === 'page_view' ? 'visibility' : e.event_type === 'search' ? 'search' : 'touch_app'}
                </span>
              </div>
              <div style={{ flex: 1 }}>
                <div style={{ color: '#fff', fontSize: 13, fontWeight: 600 }}>{e.event_type}</div>
                {e.feature_name && <div style={{ color: 'rgba(255,255,255,0.4)', fontSize: 11, marginTop: 1 }}>Feature: {e.feature_name}</div>}
              </div>
              <div style={{ color: 'rgba(255,255,255,0.3)', fontSize: 11 }}>
                {e.timestamp ? new Date(e.timestamp).toLocaleString('en-US', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' }) : '—'}
              </div>
            </div>
          ))}
          {user.recent_events.length === 0 && <div style={{ color: 'rgba(255,255,255,0.25)', textAlign: 'center', padding: 24 }}>No events recorded.</div>}
        </div>
      </div>

      {/* Root Cause */}
      {user.root_cause && (
        <div style={{ background: 'linear-gradient(135deg, rgba(139,92,246,0.08), rgba(99,102,241,0.08))', border: `1px solid rgba(139,92,246,0.2)`, borderRadius: 16, padding: 24, backdropFilter: 'blur(10px)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
            <span className="material-symbols-outlined" style={{ fontSize: 18, color: '#a855f7' }}>psychology</span>
            <span style={{ color: '#fff', fontWeight: 700, fontSize: 15 }}>Root Cause Analysis</span>
          </div>
          <div style={{ color: 'rgba(255,255,255,0.8)', fontSize: 14, lineHeight: 1.6 }}>{user.root_cause}</div>
        </div>
      )}

      {/* SHAP Explanation */}
      <div style={{ background: C.card, border: `1px solid ${C.border}`, borderRadius: 16, padding: 24, backdropFilter: 'blur(10px)' }}>
        <div style={{ color: '#fff', fontWeight: 700, fontSize: 15, marginBottom: 8 }}>Why this user is at risk</div>
        <div style={{ color: 'rgba(255,255,255,0.35)', fontSize: 12, marginBottom: 12 }}>Top contributing features from SHAP</div>
        {user.shap_explanation?.top_reasons?.length > 0 ? (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            {user.shap_explanation.top_reasons.map((t, i) => (
              <div key={i} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '10px 12px', borderRadius: 8, background: 'rgba(255,255,255,0.02)' }}>
                <div style={{ color: '#fff', fontWeight: 700 }}>{t.feature}</div>
                <div style={{ color: 'rgba(255,255,255,0.7)', fontSize: 13 }}>{typeof t.impact === 'number' ? t.impact.toFixed(3) : t.impact}</div>
              </div>
            ))}
          </div>
        ) : (
          <div style={{ color: 'rgba(255,255,255,0.3)' }}>No explanation available.</div>
        )}
      </div>
    </div>
  );
}
