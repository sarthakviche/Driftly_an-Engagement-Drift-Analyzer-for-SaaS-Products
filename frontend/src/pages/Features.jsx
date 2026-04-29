import React, { useEffect, useState } from 'react';
import axios from 'axios';
import {
  BarChart, Bar, RadarChart, PolarGrid, PolarAngleAxis, Radar,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell
} from 'recharts';

const API = 'http://127.0.0.1:8000';
const COLORS = ['#6366f1','#10b981','#f59e0b','#f43f5e','#0ea5e9','#8b5cf6','#14b8a6','#ec4899','#84cc16','#f97316'];
const C = { card: 'rgba(255,255,255,0.03)', border: 'rgba(99,102,241,0.15)' };
const tooltipStyle = { background: '#1a1a2e', border: '1px solid rgba(99,102,241,0.3)', borderRadius: 10, color: '#fff', fontFamily: 'Inter,sans-serif', fontSize: 12 };

function AdoptionMeter({ rate, color }) {
  const pct = rate !== undefined && rate !== null ? (rate * 100).toFixed(1) : '0.0';
  const val = rate !== undefined && rate !== null ? rate : 0;
  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
      <div style={{ position: 'relative', width: 100, height: 55 }}>
        <svg viewBox="0 0 100 55" width="100" height="55">
          <path d="M 10 50 A 40 40 0 0 1 90 50" fill="none" stroke="rgba(255,255,255,0.08)" strokeWidth="10" strokeLinecap="round" />
          <path d="M 10 50 A 40 40 0 0 1 90 50" fill="none" stroke={color} strokeWidth="10" strokeLinecap="round"
            strokeDasharray={`${val * 125.6} 125.6`} style={{ transition: 'stroke-dasharray 1s ease' }} />
        </svg>
        <div style={{ position: 'absolute', bottom: 0, left: '50%', transform: 'translateX(-50%)', textAlign: 'center' }}>
          <div style={{ color: '#fff', fontWeight: 800, fontSize: 18, fontFamily: 'Inter,sans-serif' }}>{pct}%</div>
        </div>
      </div>
    </div>
  );
}

export default function Features() {
  const [features, setFeatures] = useState([]);

  useEffect(() => {
    axios.get(`${API}/features`, {
      headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
    }).then(r => {
      setFeatures(r.data);
    }).catch(() => {});
  }, []);

  const radarData = features.map(f => ({
    feature: f.feature_name,
    adoption: parseFloat((f.adoption_rate * 100).toFixed(1)),
  }));

  const barData = features.map(f => ({
    feature: f.feature_name,
    usage: f.usage_count,
  })).sort((a,b) => b.usage - a.usage);

  return (
    <div style={{ padding: 32, fontFamily: 'Inter,sans-serif', display: 'flex', flexDirection: 'column', gap: 24 }}>
      {/* Feature Cards Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5,1fr)', gap: 14 }}>
        {features.map((f, i) => {
          const color = COLORS[i % COLORS.length];
          return (
            <div key={f.feature_name}
              style={{ background: C.card, border: `1px solid ${C.border}`, borderRadius: 16, padding: 20, transition: 'all 0.2s', backdropFilter: 'blur(10px)' }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 16 }}>
                <div style={{ background: `${color}20`, border: `1px solid ${color}40`, borderRadius: 10, padding: '6px 8px' }}>
                  <span className="material-symbols-outlined" style={{ fontSize: 18, color }}>{
                    ['search','shopping_cart','payment','person','recommend','analytics','download','notifications','settings','chat'][i % 10]
                  }</span>
                </div>
              </div>
              <div style={{ color: '#fff', fontWeight: 700, fontSize: 14, textTransform: 'capitalize', marginBottom: 8 }}>{f.feature_name}</div>
              <AdoptionMeter rate={f.adoption_rate} color={color} />
              <div style={{ marginTop: 12, display: 'flex', justifyContent: 'center' }}>
                <div style={{ textAlign: 'center' }}>
                  <div style={{ color: 'rgba(255,255,255,0.35)', fontSize: 10, textTransform: 'uppercase', fontWeight: 600 }}>Total Uses</div>
                  <div style={{ color, fontWeight: 700, fontSize: 16 }}>{f.usage_count}</div>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Bottom: Bar chart + Radar */}
      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 16 }}>
        <div style={{ background: C.card, border: `1px solid ${C.border}`, borderRadius: 16, padding: 24, backdropFilter: 'blur(10px)' }}>
          <div style={{ color: '#fff', fontWeight: 700, fontSize: 15, marginBottom: 4 }}>Feature Usage Distribution</div>
          <div style={{ color: 'rgba(255,255,255,0.35)', fontSize: 12, marginBottom: 20 }}>Total number of times each feature was used</div>
          <div style={{ height: 240 }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={barData}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} />
                <XAxis dataKey="feature" tick={{ fill: 'rgba(255,255,255,0.35)', fontSize: 11 }} />
                <YAxis tick={{ fill: 'rgba(255,255,255,0.35)', fontSize: 11 }} />
                <Tooltip contentStyle={tooltipStyle} cursor={{ fill: 'rgba(255,255,255,0.02)' }} />
                <Bar dataKey="usage" radius={[4,4,0,0]}>
                  {barData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div style={{ background: C.card, border: `1px solid ${C.border}`, borderRadius: 16, padding: 24, backdropFilter: 'blur(10px)' }}>
          <div style={{ color: '#fff', fontWeight: 700, fontSize: 15, marginBottom: 4 }}>Adoption Radar</div>
          <div style={{ color: 'rgba(255,255,255,0.35)', fontSize: 12, marginBottom: 12 }}>Feature adoption rate comparison</div>
          <div style={{ height: 240 }}>
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart data={radarData}>
                <PolarGrid stroke="rgba(255,255,255,0.08)" />
                <PolarAngleAxis dataKey="feature" tick={{ fill: 'rgba(255,255,255,0.45)', fontSize: 10 }} />
                <Radar dataKey="adoption" fill="#6366f1" fillOpacity={0.25} stroke="#6366f1" strokeWidth={2} dot={{ fill: '#6366f1', r: 4 }} />
                <Tooltip contentStyle={tooltipStyle} formatter={v => [`${v}%`, 'Adoption']} />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}
