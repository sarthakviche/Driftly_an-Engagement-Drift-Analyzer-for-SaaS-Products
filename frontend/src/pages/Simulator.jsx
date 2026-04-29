import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API = 'http://127.0.0.1:8000';

export default function Simulator() {
  const [orgName, setOrgName] = useState('Loading...');
  const [numUsers, setNumUsers] = useState(500);
  const [mode, setMode] = useState('replace');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [progress, setProgress] = useState('');

  useEffect(() => {
    axios.get(`${API}/auth/me`).then(r => {
      if (r.data.org_name) setOrgName(r.data.org_name);
    }).catch(() => {});
  }, []);

  const handleGenerate = async () => {
    if (numUsers < 1 || numUsers > 5000) {
      setError('Number of users must be between 1 and 5000');
      return;
    }

    if (mode === 'replace') {
      if (!window.confirm('This will DELETE all existing data for your organization and replace with new synthetic data. Continue?')) return;
    }

    setLoading(true);
    setError(null);
    setResult(null);
    setProgress('Generating users, sessions, and events...');

    try {
      const res = await axios.post(`${API}/simulate/generate`, {
        num_users: numUsers,
        mode: mode
      });

      setResult(res.data);
      setProgress('');
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Simulation failed');
      setProgress('');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: 32, fontFamily: 'Inter,sans-serif', maxWidth: 900, margin: '0 auto' }}>
      {/* Header */}
      <div style={{ marginBottom: 32, padding: 24, borderRadius: 16, background: 'linear-gradient(135deg, rgba(99,102,241,0.1), rgba(139,92,246,0.1))', border: '1px solid rgba(99,102,241,0.2)' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div>
            <h2 style={{ color: '#fff', fontSize: 24, fontWeight: 800, marginBottom: 8 }}>Data Simulation Engine</h2>
            <p style={{ color: 'rgba(255,255,255,0.6)', fontSize: 14 }}>
              Generate realistic synthetic data for <span style={{ color: '#8b5cf6', fontWeight: 600 }}>{orgName}</span>
            </p>
          </div>
          <div style={{ width: 48, height: 48, borderRadius: '50%', background: 'linear-gradient(135deg, #6366f1, #8b5cf6)', display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 8px 16px rgba(99,102,241,0.3)' }}>
            <span className="material-symbols-outlined text-white" style={{ fontSize: 24 }}>science</span>
          </div>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 24, marginBottom: 32 }}>
        {/* Configuration */}
        <div style={{ background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.05)', borderRadius: 16, padding: 24 }}>
          <h3 style={{ color: '#fff', fontSize: 18, fontWeight: 700, marginBottom: 20 }}>Configuration</h3>
          
          <div style={{ marginBottom: 20 }}>
            <label style={{ display: 'block', color: 'rgba(255,255,255,0.7)', fontSize: 12, fontWeight: 600, marginBottom: 8, textTransform: 'uppercase', letterSpacing: '0.06em' }}>Number of Users</label>
            <input
              type="number"
              value={numUsers}
              onChange={e => setNumUsers(Math.max(1, Math.min(5000, parseInt(e.target.value) || 1)))}
              style={{ width: '100%', background: 'rgba(0,0,0,0.2)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 8, padding: '12px 14px', color: '#fff', fontSize: 16, fontWeight: 700, fontFamily: 'Inter,sans-serif', outline: 'none' }}
              min={1} max={5000}
            />
            <div style={{ color: 'rgba(255,255,255,0.35)', fontSize: 11, marginTop: 4 }}>Range: 1 – 5,000 users</div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr 1fr', gap: 8, marginBottom: 8 }}>
            {[100, 250, 500, 1000].map(n => (
              <button key={n} onClick={() => setNumUsers(n)}
                style={{ padding: '8px 0', borderRadius: 8, border: numUsers === n ? '1px solid #6366f1' : '1px solid rgba(255,255,255,0.1)', background: numUsers === n ? 'rgba(99,102,241,0.2)' : 'rgba(255,255,255,0.02)', color: numUsers === n ? '#fff' : 'rgba(255,255,255,0.5)', fontSize: 13, fontWeight: 600, cursor: 'pointer', transition: 'all 0.2s' }}>
                {n}
              </button>
            ))}
          </div>
        </div>

        {/* Mode Selection */}
        <div style={{ background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.05)', borderRadius: 16, padding: 24 }}>
          <h3 style={{ color: '#fff', fontSize: 18, fontWeight: 700, marginBottom: 20 }}>Data Mode</h3>
          
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            <div onClick={() => setMode('replace')} style={{ padding: 16, borderRadius: 12, cursor: 'pointer', transition: 'all 0.2s', background: mode === 'replace' ? 'rgba(239,68,68,0.1)' : 'rgba(255,255,255,0.02)', border: mode === 'replace' ? '1px solid rgba(239,68,68,0.4)' : '1px solid rgba(255,255,255,0.08)' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 6 }}>
                <div style={{ width: 18, height: 18, borderRadius: '50%', border: mode === 'replace' ? '5px solid #ef4444' : '2px solid rgba(255,255,255,0.3)' }} />
                <span style={{ color: '#fff', fontWeight: 600, fontSize: 15 }}>Replace Existing</span>
              </div>
              <div style={{ color: 'rgba(255,255,255,0.45)', fontSize: 12, marginLeft: 28 }}>Wipe all current data before generating fresh dataset</div>
            </div>

            <div onClick={() => setMode('append')} style={{ padding: 16, borderRadius: 12, cursor: 'pointer', transition: 'all 0.2s', background: mode === 'append' ? 'rgba(34,197,94,0.1)' : 'rgba(255,255,255,0.02)', border: mode === 'append' ? '1px solid rgba(34,197,94,0.4)' : '1px solid rgba(255,255,255,0.08)' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 6 }}>
                <div style={{ width: 18, height: 18, borderRadius: '50%', border: mode === 'append' ? '5px solid #22c55e' : '2px solid rgba(255,255,255,0.3)' }} />
                <span style={{ color: '#fff', fontWeight: 600, fontSize: 15 }}>Append</span>
              </div>
              <div style={{ color: 'rgba(255,255,255,0.45)', fontSize: 12, marginLeft: 28 }}>Add new users to existing data</div>
            </div>
          </div>
        </div>
      </div>

      {/* Profile Legend */}
      <div style={{ background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.05)', borderRadius: 16, padding: 20, marginBottom: 24 }}>
        <div style={{ color: 'rgba(255,255,255,0.5)', fontSize: 12, fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: 12 }}>Simulated Behavioral Profiles</div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 12 }}>
          {[
            { name: 'Active', pct: '30%', color: '#10b981', desc: 'High frequency, stable usage' },
            { name: 'Declining', pct: '25%', color: '#f59e0b', desc: 'Gradual session drops' },
            { name: 'At-Risk', pct: '25%', color: '#f43f5e', desc: 'Sharp drop in last 7 days' },
            { name: 'Churned', pct: '20%', color: '#64748b', desc: 'No recent activity' },
          ].map(p => (
            <div key={p.name} style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <div style={{ width: 10, height: 10, borderRadius: 3, background: p.color, flexShrink: 0 }} />
              <div>
                <div style={{ color: '#fff', fontWeight: 600, fontSize: 13 }}>{p.name} <span style={{ color: 'rgba(255,255,255,0.35)' }}>({p.pct})</span></div>
                <div style={{ color: 'rgba(255,255,255,0.35)', fontSize: 11 }}>{p.desc}</div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Generate Button */}
      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
        <button
          onClick={handleGenerate}
          disabled={loading}
          style={{
            display: 'flex', alignItems: 'center', gap: 12, padding: '16px 40px', borderRadius: 12, border: 'none',
            background: loading ? 'rgba(99,102,241,0.4)' : 'linear-gradient(135deg, #6366f1, #8b5cf6)',
            color: '#fff', fontSize: 16, fontWeight: 700, cursor: loading ? 'not-allowed' : 'pointer',
            boxShadow: loading ? 'none' : '0 10px 25px rgba(99,102,241,0.4)', transition: 'all 0.3s',
            transform: loading ? 'none' : undefined
          }}>
          <span className="material-symbols-outlined" style={{ fontSize: 22 }}>{loading ? 'hourglass_top' : 'science'}</span>
          {loading ? 'Generating Dataset...' : 'Generate Dataset'}
        </button>

        {progress && (
          <div style={{ marginTop: 16, display: 'flex', alignItems: 'center', gap: 8 }}>
            <div style={{ width: 16, height: 16, border: '2px solid rgba(99,102,241,0.3)', borderTop: '2px solid #6366f1', borderRadius: '50%', animation: 'spin 1s linear infinite' }} />
            <span style={{ color: 'rgba(255,255,255,0.6)', fontSize: 13 }}>{progress}</span>
            <style>{`@keyframes spin{to{transform:rotate(360deg)}}`}</style>
          </div>
        )}

        {error && (
          <div style={{ marginTop: 16, padding: '12px 20px', borderRadius: 10, background: 'rgba(239,68,68,0.1)', border: '1px solid rgba(239,68,68,0.3)', display: 'flex', alignItems: 'center', gap: 8 }}>
            <span className="material-symbols-outlined" style={{ color: '#ef4444', fontSize: 18 }}>error</span>
            <span style={{ color: '#ef4444', fontSize: 14 }}>{error}</span>
          </div>
        )}

        {result && (
          <div style={{ marginTop: 24, padding: 24, borderRadius: 16, background: 'rgba(34,197,94,0.08)', border: '1px solid rgba(34,197,94,0.25)', width: '100%', maxWidth: 500 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 16 }}>
              <span className="material-symbols-outlined" style={{ color: '#22c55e', fontSize: 22 }}>check_circle</span>
              <span style={{ color: '#22c55e', fontWeight: 700, fontSize: 16 }}>Simulation Complete</span>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 12 }}>
              {[
                { label: 'Users', value: result.users_created?.toLocaleString(), icon: 'group' },
                { label: 'Sessions', value: result.sessions_created?.toLocaleString(), icon: 'play_circle' },
                { label: 'Events', value: result.events_created?.toLocaleString(), icon: 'touch_app' },
              ].map(s => (
                <div key={s.label} style={{ textAlign: 'center', padding: 12, borderRadius: 10, background: 'rgba(255,255,255,0.03)' }}>
                  <span className="material-symbols-outlined" style={{ color: '#22c55e', fontSize: 20, marginBottom: 4 }}>{s.icon}</span>
                  <div style={{ color: '#fff', fontWeight: 800, fontSize: 20 }}>{s.value}</div>
                  <div style={{ color: 'rgba(255,255,255,0.4)', fontSize: 11, textTransform: 'uppercase', fontWeight: 600 }}>{s.label}</div>
                </div>
              ))}
            </div>
            <div style={{ marginTop: 12, color: 'rgba(255,255,255,0.5)', fontSize: 12, textAlign: 'center' }}>
              All analytics, ML predictions, and SHAP explanations have been computed.
            </div>
          </div>
        )}
      </div>

      {/* Pipeline info */}
      <div style={{ marginTop: 32, padding: 16, borderRadius: 12, background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.05)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 8 }}>
          <span className="material-symbols-outlined" style={{ fontSize: 16, color: '#a855f7' }}>info</span>
          <span style={{ color: '#fff', fontWeight: 600, fontSize: 13 }}>Post-Simulation Pipeline</span>
        </div>
        <div style={{ color: 'rgba(255,255,255,0.45)', fontSize: 12, lineHeight: 1.6 }}>
          After generation, the system automatically runs:
          <span style={{ color: '#6366f1', margin: '0 4px' }}>Engagement Metrics</span> →
          <span style={{ color: '#6366f1', margin: '0 4px' }}>Feature Usage</span> →
          <span style={{ color: '#6366f1', margin: '0 4px' }}>Drift Detection</span> →
          <span style={{ color: '#6366f1', margin: '0 4px' }}>Churn Prediction</span> →
          <span style={{ color: '#6366f1', margin: '0 4px' }}>SHAP Explainability</span> →
          <span style={{ color: '#6366f1', margin: '0 4px' }}>Root Cause Analysis</span>
        </div>
      </div>
    </div>
  );
}
