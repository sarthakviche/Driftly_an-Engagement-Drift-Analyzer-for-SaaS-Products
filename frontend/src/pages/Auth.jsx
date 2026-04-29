import React, { useState } from 'react';
import axios from 'axios';

const API = 'http://127.0.0.1:8000/auth';

export default function Auth({ setToken }) {
  const [isLogin, setIsLogin] = useState(false);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [orgName, setOrgName] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const endpoint = isLogin ? '/login' : '/signup';
      const payload = isLogin ? { email, password } : { email, password, org_name: orgName || undefined };
      const res = await axios.post(`${API}${endpoint}`, payload);
      
      const { access_token } = res.data;
      localStorage.setItem('token', access_token);
      setToken(access_token);
    } catch (err) {
      setError(err.response?.data?.detail || 'Authentication failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#080814' }}>
      <div style={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(99,102,241,0.15)', borderRadius: 16, padding: 40, width: '100%', maxWidth: 400, backdropFilter: 'blur(10px)' }}>
        <div style={{ textAlign: 'center', marginBottom: 32 }}>
          <div style={{ width: 48, height: 48, borderRadius: 12, background: 'linear-gradient(135deg,#6366f1,#8b5cf6)', display: 'inline-flex', alignItems: 'center', justifyContent: 'center', marginBottom: 16 }}>
            <span className="material-symbols-outlined text-white" style={{ fontSize: 24 }}>analytics</span>
          </div>
          <h2 style={{ color: '#fff', fontSize: 24, fontWeight: 800, fontFamily: 'Inter,sans-serif' }}>
            {isLogin ? 'Welcome back' : 'Create an account'}
          </h2>
          <p style={{ color: 'rgba(255,255,255,0.5)', fontSize: 14, fontFamily: 'Inter,sans-serif', marginTop: 8 }}>
            {isLogin ? 'Enter your details to access Driftly.' : 'Sign up to start analyzing.'}
          </p>
        </div>

        {error && (
          <div style={{ background: 'rgba(244,63,94,0.1)', border: '1px solid rgba(244,63,94,0.2)', color: '#f43f5e', padding: 12, borderRadius: 8, marginBottom: 20, fontSize: 13, fontFamily: 'Inter,sans-serif', textAlign: 'center' }}>
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          {!isLogin && (
            <div>
              <label style={{ display: 'block', color: 'rgba(255,255,255,0.7)', fontSize: 12, fontWeight: 600, fontFamily: 'Inter,sans-serif', marginBottom: 6 }}>Organization Name</label>
              <input 
                type="text" 
                value={orgName}
                onChange={e => setOrgName(e.target.value)}
                style={{ width: '100%', background: 'rgba(0,0,0,0.2)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 8, padding: '10px 14px', color: '#fff', fontSize: 14, fontFamily: 'Inter,sans-serif', outline: 'none' }}
                placeholder="My Company"
              />
            </div>
          )}
          <div>
            <label style={{ display: 'block', color: 'rgba(255,255,255,0.7)', fontSize: 12, fontWeight: 600, fontFamily: 'Inter,sans-serif', marginBottom: 6 }}>Email</label>
            <input 
              type="email" 
              required
              value={email}
              onChange={e => setEmail(e.target.value)}
              style={{ width: '100%', background: 'rgba(0,0,0,0.2)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 8, padding: '10px 14px', color: '#fff', fontSize: 14, fontFamily: 'Inter,sans-serif', outline: 'none' }}
              placeholder="you@example.com"
            />
          </div>
          <div>
            <label style={{ display: 'block', color: 'rgba(255,255,255,0.7)', fontSize: 12, fontWeight: 600, fontFamily: 'Inter,sans-serif', marginBottom: 6 }}>Password</label>
            <input 
              type="password" 
              required
              value={password}
              onChange={e => setPassword(e.target.value)}
              style={{ width: '100%', background: 'rgba(0,0,0,0.2)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 8, padding: '10px 14px', color: '#fff', fontSize: 14, fontFamily: 'Inter,sans-serif', outline: 'none' }}
              placeholder="••••••••"
            />
          </div>

          <button 
            type="submit"
            disabled={loading}
            style={{ width: '100%', background: '#6366f1', color: '#fff', border: 'none', borderRadius: 8, padding: '12px', fontSize: 14, fontWeight: 600, fontFamily: 'Inter,sans-serif', cursor: loading ? 'not-allowed' : 'pointer', opacity: loading ? 0.7 : 1, marginTop: 8 }}
          >
            {loading ? 'Processing...' : (isLogin ? 'Sign In' : 'Sign Up')}
          </button>
        </form>

        <div style={{ textAlign: 'center', marginTop: 24 }}>
          <button 
            type="button"
            onClick={() => setIsLogin(!isLogin)}
            style={{ background: 'transparent', border: 'none', color: '#6366f1', fontSize: 13, fontFamily: 'Inter,sans-serif', cursor: 'pointer' }}
          >
            {isLogin ? "Don't have an account? Sign up" : 'Already have an account? Sign in'}
          </button>
        </div>
      </div>
    </div>
  );
}
