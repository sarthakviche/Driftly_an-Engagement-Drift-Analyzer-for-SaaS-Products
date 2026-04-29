import React, { useEffect, useState } from 'react';
import axios from 'axios';
import {
  AreaChart, Area, LineChart, Line, BarChart, Bar,
  PieChart, Pie, Cell, RadialBarChart, RadialBar,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend
} from 'recharts';

const API = 'http://127.0.0.1:8000';
const C = { indigo: '#6366f1', violet: '#8b5cf6', emerald: '#10b981', amber: '#f59e0b', rose: '#f43f5e', sky: '#0ea5e9', card: 'rgba(255,255,255,0.03)', border: 'rgba(99,102,241,0.15)' };

function KPICard({ label, value, sub, icon, color = C.indigo, trend }) {
  return (
    <div style={{ background: C.card, border: `1px solid ${C.border}`, borderRadius: 16, padding: '20px 24px', display: 'flex', flexDirection: 'column', gap: 12, position: 'relative', overflow: 'hidden', backdropFilter: 'blur(10px)' }}>
      <div style={{ position: 'absolute', top: -20, right: -20, width: 80, height: 80, borderRadius: '50%', background: `${color}18` }} />
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <span style={{ color: 'rgba(255,255,255,0.45)', fontSize: 12, fontWeight: 600, letterSpacing: '0.08em', fontFamily: 'Inter,sans-serif', textTransform: 'uppercase' }}>{label}</span>
        <div style={{ background: `${color}20`, border: `1px solid ${color}40`, borderRadius: 10, padding: '6px 8px', display: 'flex', alignItems: 'center' }}>
          <span className="material-symbols-outlined" style={{ fontSize: 18, color }}>{icon}</span>
        </div>
      </div>
      <div style={{ color: '#fff', fontSize: 32, fontWeight: 800, fontFamily: 'Inter,sans-serif', letterSpacing: '-0.04em', lineHeight: 1 }}>{value}</div>
      {sub && <div style={{ color: 'rgba(255,255,255,0.35)', fontSize: 12, fontFamily: 'Inter,sans-serif' }}>{sub}</div>}
      {trend !== undefined && (
        <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
          <span className="material-symbols-outlined" style={{ fontSize: 14, color: trend >= 0 ? C.emerald : C.rose }}>{trend >= 0 ? 'trending_up' : 'trending_down'}</span>
          <span style={{ color: trend >= 0 ? C.emerald : C.rose, fontSize: 12, fontWeight: 700 }}>{Math.abs(trend)}%</span>
          <span style={{ color: 'rgba(255,255,255,0.3)', fontSize: 12 }}>vs last week</span>
        </div>
      )}
    </div>
  );
}

function ChartCard({ title, subtitle, children, height = 240 }) {
  return (
    <div style={{ background: C.card, border: `1px solid ${C.border}`, borderRadius: 16, padding: 24, backdropFilter: 'blur(10px)' }}>
      <div style={{ marginBottom: 20 }}>
        <div style={{ color: '#fff', fontWeight: 700, fontSize: 15, fontFamily: 'Inter,sans-serif' }}>{title}</div>
        {subtitle && <div style={{ color: 'rgba(255,255,255,0.35)', fontSize: 12, fontFamily: 'Inter,sans-serif', marginTop: 2 }}>{subtitle}</div>}
      </div>
      <div style={{ height }}>{children}</div>
    </div>
  );
}

const tooltipStyle = { background: '#1a1a2e', border: '1px solid rgba(99,102,241,0.3)', borderRadius: 10, color: '#fff', fontFamily: 'Inter,sans-serif', fontSize: 12 };

function RiskDonut({ data }) {
  const total = (data.active || 0) + (data.declining || 0) + (data.at_risk || 0);
  const slices = [
    { name: 'Active', value: data.active || 0, color: C.emerald },
    { name: 'Declining', value: data.declining || 0, color: C.amber },
    { name: 'At Risk', value: data.at_risk || 0, color: C.rose },
  ];
  return (
    <div style={{ position: 'relative', display: 'flex', alignItems: 'center', gap: 32 }}>
      <div style={{ position: 'relative', width: 180, height: 180 }}>
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie data={slices} cx="50%" cy="50%" innerRadius={58} outerRadius={80} dataKey="value" paddingAngle={3} stroke="none">
              {slices.map((s, i) => <Cell key={i} fill={s.color} />)}
            </Pie>
            <Tooltip contentStyle={tooltipStyle} />
          </PieChart>
        </ResponsiveContainer>
        <div style={{ position:'absolute',top:'50%',left:'50%',transform:'translate(-50%,-50%)',textAlign:'center' }}>
          <div style={{ color:'#fff',fontWeight:800,fontSize:24,fontFamily:'Inter,sans-serif' }}>{total}</div>
          <div style={{ color:'rgba(255,255,255,0.35)',fontSize:10,fontFamily:'Inter,sans-serif' }}>USERS</div>
        </div>
      </div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
        {slices.map(s => (
          <div key={s.name} style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <div style={{ width: 10, height: 10, borderRadius: 3, background: s.color }} />
            <span style={{ color: 'rgba(255,255,255,0.6)', fontSize: 13, fontFamily: 'Inter,sans-serif', width: 70 }}>{s.name}</span>
            <span style={{ color: '#fff', fontWeight: 700, fontSize: 14, fontFamily: 'Inter,sans-serif' }}>{s.value}</span>
            <span style={{ color: 'rgba(255,255,255,0.3)', fontSize: 11 }}>{total ? ((s.value / total) * 100).toFixed(0) : 0}%</span>
          </div>
        ))}
      </div>
    </div>
  );
}

function DriftHistogram({ scores }) {
  if (!scores?.length) return null;
  const buckets = Array.from({ length: 10 }, (_, i) => ({ range: `${(i - 5) * 20}%`, count: 0 }));
  scores.forEach(s => {
    const idx = Math.min(9, Math.max(0, Math.floor((s + 100) / 20)));
    buckets[idx].count += 1;
  });
  return (
    <ResponsiveContainer width="100%" height="100%">
      <BarChart data={buckets} margin={{ top: 0, right: 0, bottom: 0, left: -10 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
        <XAxis dataKey="range" tick={{ fill: 'rgba(255,255,255,0.35)', fontSize: 10, fontFamily: 'Inter' }} />
        <YAxis tick={{ fill: 'rgba(255,255,255,0.35)', fontSize: 10, fontFamily: 'Inter' }} />
        <Tooltip contentStyle={tooltipStyle} />
        <Bar dataKey="count" radius={[4, 4, 0, 0]}>
          {buckets.map((b, i) => {
            const pct = parseInt(b.range);
            const color = pct >= 0 ? C.emerald : pct >= -30 ? C.amber : C.rose;
            return <Cell key={i} fill={color} />;
          })}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}

export default function Dashboard() {
  const [d, setD] = useState(null);
  const [cohort, setCohort] = useState([]);
  const [events, setEvents] = useState([]);
  const [topRiskUsers, setTopRiskUsers] = useState([]);

  useEffect(() => {
    axios.get(`${API}/dashboard`).then(r => setD(r.data)).catch(() => {});
    axios.get(`${API}/analytics/cohort`).then(r => setCohort(r.data)).catch(() => {});
    axios.get(`${API}/analytics/events/breakdown`).then(r => setEvents(r.data)).catch(() => {});
    axios.get(`${API}/users/risk`).then(r => {
      const top = (r.data || []).sort((a,b) => (b.churn_probability || 0) - (a.churn_probability || 0)).slice(0,6);
      setTopRiskUsers(top);
    }).catch(() => {});
  }, []);

  if (!d) return (
    <div style={{ height: '80vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ textAlign: 'center' }}>
        <div style={{ width: 48, height: 48, border: '3px solid rgba(99,102,241,0.3)', borderTop: '3px solid #6366f1', borderRadius: '50%', margin: '0 auto 16px', animation: 'spin 1s linear infinite' }} />
        <div style={{ color: 'rgba(255,255,255,0.4)', fontFamily: 'Inter,sans-serif' }}>Loading analytics...</div>
      </div>
      <style>{`@keyframes spin{to{transform:rotate(360deg)}}`}</style>
    </div>
  );

  const trend = d.engagement_trend || [];
  const risk = d.risk_distribution || {};
  const total = d.total_users || 0;
  const churnRisk = total > 0 ? ((risk.at_risk || 0) / total * 100).toFixed(1) : 0;
  const healthScore = total > 0 ? Math.round((risk.active || 0) / total * 100) : 0;

  return (
    <div style={{ padding: 32, fontFamily: 'Inter,sans-serif', display: 'flex', flexDirection: 'column', gap: 24 }}>
      <style>{`@keyframes spin{to{transform:rotate(360deg)}}`}</style>

      {/* Insights Section */}
      {d.insights && d.insights.length > 0 && (
        <div style={{ background: 'linear-gradient(135deg, rgba(99,102,241,0.1), rgba(139,92,246,0.1))', border: `1px solid ${C.indigo}40`, borderRadius: 16, padding: 24, display: 'flex', flexDirection: 'column', gap: 12 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <span className="material-symbols-outlined" style={{ color: C.indigo, fontSize: 20 }}>lightbulb</span>
            <span style={{ color: '#fff', fontWeight: 700, fontSize: 16, fontFamily: 'Inter,sans-serif' }}>Insights & Recommendations</span>
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 12 }}>
            {d.insights.slice(0, 4).map((insight, idx) => (
              <div key={idx} style={{ background: 'rgba(0,0,0,0.2)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 8, padding: '10px 16px', color: 'rgba(255,255,255,0.8)', fontSize: 13, display: 'flex', alignItems: 'center', gap: 8 }}>
                <span style={{ width: 6, height: 6, borderRadius: '50%', background: C.emerald }}></span>
                {insight}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* KPI Row */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5,1fr)', gap: 16 }}>
        <KPICard label="Total Users"     value={d.total_users?.toLocaleString()}      icon="group"        color={C.indigo} sub="Registered users" trend={4.2} />
        <KPICard label="Weekly Active"   value={d.weekly_active_users?.toLocaleString()} icon="person_check" color={C.emerald} sub="Active this week" trend={2.1} />
        <KPICard label="Total Sessions"  value={d.total_sessions?.toLocaleString()}    icon="play_circle"  color={C.sky}  sub="All-time sessions" trend={7.8} />
        <KPICard label="Avg Session"     value={`${d.avg_session_mins}m`}              icon="timer"        color={C.violet} sub="Minutes per session" />
        <KPICard label="Churn Risk"      value={`${churnRisk}%`}                       icon="warning"      color={C.rose}  sub="At-risk users" trend={-1.5} />
      </div>

      {/* Row 2: Engagement Trend + Risk Donut */}
      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 16 }}>
        <ChartCard title="Engagement Trend" subtitle="Average weekly engagement score across all users" height={240}>
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={trend}>
              <defs>
                <linearGradient id="g1" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%"   stopColor={C.indigo} stopOpacity={0.4} />
                  <stop offset="100%" stopColor={C.indigo} stopOpacity={0} />
                </linearGradient>
                <linearGradient id="g2" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%"   stopColor={C.violet} stopOpacity={0.3} />
                  <stop offset="100%" stopColor={C.violet} stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
              <XAxis dataKey="week" tick={{ fill: 'rgba(255,255,255,0.35)', fontSize: 11 }} tickFormatter={w => w.slice(5)} />
              <YAxis tick={{ fill: 'rgba(255,255,255,0.35)', fontSize: 11 }} />
              <Tooltip contentStyle={tooltipStyle} />
              <Legend wrapperStyle={{ color: 'rgba(255,255,255,0.5)', fontSize: 12 }} />
              <Area type="monotone" dataKey="average_score" name="Eng. Score" stroke={C.indigo} fill="url(#g1)" strokeWidth={2.5} dot={{ fill: C.indigo, r: 4 }} />
              <Area type="monotone" dataKey="avg_sessions"  name="Avg Sessions" stroke={C.violet} fill="url(#g2)" strokeWidth={2} dot={false} />
            </AreaChart>
          </ResponsiveContainer>
        </ChartCard>

        <div style={{ background: C.card, border: `1px solid ${C.border}`, borderRadius: 16, padding: 24, backdropFilter: 'blur(10px)' }}>
          <div style={{ color: '#fff', fontWeight: 700, fontSize: 15, marginBottom: 4 }}>User Health</div>
          <div style={{ color: 'rgba(255,255,255,0.35)', fontSize: 12, marginBottom: 20 }}>Risk distribution breakdown</div>
          <RiskDonut data={risk} />
            {topRiskUsers.length > 0 && (
              <div style={{ marginTop: 18 }}>
                <div style={{ color: 'rgba(255,255,255,0.6)', fontSize: 12, marginBottom: 8 }}>Top At-Risk Users</div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                  {topRiskUsers.map(u => (
                    <a key={u.user_id} href={`#/users/${u.user_id}`} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '8px 10px', borderRadius: 8, background: 'rgba(255,255,255,0.02)', textDecoration: 'none' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                        <div style={{ width: 28, height: 28, borderRadius: '50%', background: `hsl(${(u.user_id * 37) % 360},60%,40%)`, display:'flex',alignItems:'center',justifyContent:'center', color:'#fff', fontWeight:700 }}>{u.user_id}</div>
                        <div style={{ color: '#fff', fontWeight: 700 }}>User #{u.user_id}</div>
                      </div>
                      <div style={{ textAlign: 'right' }}>
                        <div style={{ color: '#fff', fontWeight: 800 }}>{((u.churn_probability||0)*100).toFixed(1)}%</div>
                        <div style={{ color: 'rgba(255,255,255,0.35)', fontSize: 12 }}>{u.risk_level}</div>
                      </div>
                    </a>
                  ))}
                </div>
              </div>
            )}
          <div style={{ marginTop: 20, padding: '12px 16px', background: 'rgba(99,102,241,0.08)', borderRadius: 12, border: '1px solid rgba(99,102,241,0.15)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ color: 'rgba(255,255,255,0.5)', fontSize: 12 }}>Health Score</span>
              <span style={{ color: healthScore > 60 ? C.emerald : healthScore > 40 ? C.amber : C.rose, fontWeight: 800, fontSize: 20 }}>{healthScore}%</span>
            </div>
          </div>
        </div>
      </div>

      {/* Row 3: Sessions/Events + Cohort Retention */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
        <ChartCard title="Sessions & Events Per Week" subtitle="Volume trend over time" height={220}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={trend}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
              <XAxis dataKey="week" tick={{ fill: 'rgba(255,255,255,0.35)', fontSize: 11 }} tickFormatter={w => w.slice(5)} />
              <YAxis tick={{ fill: 'rgba(255,255,255,0.35)', fontSize: 11 }} />
              <Tooltip contentStyle={tooltipStyle} />
              <Legend wrapperStyle={{ color: 'rgba(255,255,255,0.5)', fontSize: 12 }} />
              <Bar dataKey="avg_sessions" name="Avg Sessions" fill={C.indigo} radius={[4,4,0,0]} />
              <Bar dataKey="avg_events"   name="Avg Events"   fill={C.sky}    radius={[4,4,0,0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Cohort Retention" subtitle="% of week-1 users retained each week" height={220}>
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={cohort}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
              <XAxis dataKey="week" tick={{ fill: 'rgba(255,255,255,0.35)', fontSize: 11 }} tickFormatter={w => w.slice(5)} />
              <YAxis tick={{ fill: 'rgba(255,255,255,0.35)', fontSize: 11 }} unit="%" domain={[0, 100]} />
              <Tooltip contentStyle={tooltipStyle} formatter={v => [`${v}%`, 'Retained']} />
              <Line type="monotone" dataKey="retained_pct" stroke={C.emerald} strokeWidth={3} dot={{ fill: C.emerald, r: 5 }} />
            </LineChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>

      {/* Row 4: Event breakdown + Drift Histogram */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
        <ChartCard title="Event Type Distribution" subtitle="All-time event breakdown" height={220}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={events} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
              <XAxis type="number" tick={{ fill: 'rgba(255,255,255,0.35)', fontSize: 11 }} />
              <YAxis dataKey="event_type" type="category" tick={{ fill: 'rgba(255,255,255,0.5)', fontSize: 11 }} width={90} />
              <Tooltip contentStyle={tooltipStyle} />
              <Bar dataKey="count" fill={C.violet} radius={[0,4,4,0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Drift Score Distribution" subtitle="How users are trending vs baseline" height={220}>
          <DriftHistogram scores={d.drift_histogram || []} />
        </ChartCard>
      </div>
    </div>
  );
}
