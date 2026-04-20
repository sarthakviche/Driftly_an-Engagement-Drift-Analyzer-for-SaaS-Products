import React, { useEffect, useState } from 'react';
import axios from 'axios';
import {
  LineChart, Line, BarChart, Bar, RadarChart, PolarGrid, PolarAngleAxis, Radar,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell, Legend
} from 'recharts';

const API = 'http://127.0.0.1:8000';
const COLORS = ['#6366f1','#10b981','#f59e0b','#f43f5e','#0ea5e9','#8b5cf6','#14b8a6','#ec4899','#84cc16','#f97316'];
const C = { card: 'rgba(255,255,255,0.03)', border: 'rgba(99,102,241,0.15)' };
const tooltipStyle = { background: '#1a1a2e', border: '1px solid rgba(99,102,241,0.3)', borderRadius: 10, color: '#fff', fontFamily: 'Inter,sans-serif', fontSize: 12 };

function AdoptionMeter({ rate, color }) {
  const pct = (rate * 100).toFixed(1);
  const angle = (rate * 180);
  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
      <div style={{ position: 'relative', width: 100, height: 55 }}>
        <svg viewBox="0 0 100 55" width="100" height="55">
          <path d="M 10 50 A 40 40 0 0 1 90 50" fill="none" stroke="rgba(255,255,255,0.08)" strokeWidth="10" strokeLinecap="round" />
          <path d="M 10 50 A 40 40 0 0 1 90 50" fill="none" stroke={color} strokeWidth="10" strokeLinecap="round"
            strokeDasharray={`${rate * 125.6} 125.6`} style={{ transition: 'stroke-dasharray 1s ease' }} />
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
  const [selected, setSelected] = useState(null);

  useEffect(() => {
    axios.get(`${API}/features`).then(r => {
      setFeatures(r.data);
      if (r.data.length > 0) setSelected(r.data[0].feature_name);
    }).catch(() => {});
  }, []);

  const selectedFeature = features.find(f => f.feature_name === selected);

  const radarData = features.map(f => ({
    feature: f.feature_name,
    adoption: parseFloat((f.current_adoption_rate * 100).toFixed(1)),
  }));

  return (
    <div style={{ padding: 32, fontFamily: 'Inter,sans-serif', display: 'flex', flexDirection: 'column', gap: 24 }}>
      {/* Feature Cards Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5,1fr)', gap: 14 }}>
        {features.map((f, i) => {
          const color = COLORS[i % COLORS.length];
          const isSelected = f.feature_name === selected;
          return (
            <div key={f.feature_name} onClick={() => setSelected(f.feature_name)}
              style={{ background: isSelected ? `${color}15` : C.card, border: `1px solid ${isSelected ? color + '60' : C.border}`, borderRadius: 16, padding: 20, cursor: 'pointer', transition: 'all 0.2s', backdropFilter: 'blur(10px)' }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 16 }}>
                <div style={{ background: `${color}20`, border: `1px solid ${color}40`, borderRadius: 10, padding: '6px 8px' }}>
                  <span className="material-symbols-outlined" style={{ fontSize: 18, color }}>{
                    ['search','shopping_cart','payment','person','recommend','analytics','download','notifications','settings','chat'][i % 10]
                  }</span>
                </div>
                {isSelected && <span className="material-symbols-outlined" style={{ fontSize: 16, color }}>check_circle</span>}
              </div>
              <div style={{ color: '#fff', fontWeight: 700, fontSize: 14, textTransform: 'capitalize', marginBottom: 8 }}>{f.feature_name}</div>
              <AdoptionMeter rate={f.current_adoption_rate} color={color} />
              <div style={{ marginTop: 12, display: 'flex', justifyContent: 'space-between' }}>
                <div style={{ textAlign: 'center' }}>
                  <div style={{ color: 'rgba(255,255,255,0.35)', fontSize: 10, textTransform: 'uppercase', fontWeight: 600 }}>Uses</div>
                  <div style={{ color, fontWeight: 700, fontSize: 14 }}>{f.current_usage_count}</div>
                </div>
                <div style={{ textAlign: 'center' }}>
                  <div style={{ color: 'rgba(255,255,255,0.35)', fontSize: 10, textTransform: 'uppercase', fontWeight: 600 }}>Users</div>
                  <div style={{ color, fontWeight: 700, fontSize: 14 }}>{f.current_unique_users}</div>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Bottom: Line chart for selected + Radar */}
      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 16 }}>
        {selectedFeature && (
          <div style={{ background: C.card, border: `1px solid ${C.border}`, borderRadius: 16, padding: 24, backdropFilter: 'blur(10px)' }}>
            <div style={{ color: '#fff', fontWeight: 700, fontSize: 15, marginBottom: 4, textTransform: 'capitalize' }}>{selectedFeature.feature_name} — Weekly Trend</div>
            <div style={{ color: 'rgba(255,255,255,0.35)', fontSize: 12, marginBottom: 20 }}>Usage count and unique users over time</div>
            <div style={{ height: 220 }}>
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={selectedFeature.trends}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                  <XAxis dataKey="week" tick={{ fill: 'rgba(255,255,255,0.35)', fontSize: 11 }} tickFormatter={w => w.slice(5)} />
                  <YAxis tick={{ fill: 'rgba(255,255,255,0.35)', fontSize: 11 }} />
                  <Tooltip contentStyle={tooltipStyle} />
                  <Legend wrapperStyle={{ color: 'rgba(255,255,255,0.5)', fontSize: 12 }} />
                  <Line type="monotone" dataKey="usage_count"  name="Usage Count"   stroke={COLORS[features.findIndex(f => f.feature_name === selected) % COLORS.length]} strokeWidth={3} dot={{ r: 5 }} />
                  <Line type="monotone" dataKey="unique_users" name="Unique Users"   stroke="#94a3b8" strokeWidth={2} strokeDasharray="5 5" dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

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
