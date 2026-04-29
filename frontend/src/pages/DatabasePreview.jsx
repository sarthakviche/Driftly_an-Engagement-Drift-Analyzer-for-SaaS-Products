import React, { useEffect, useState } from 'react';
import axios from 'axios';

const API = 'http://127.0.0.1:8000';
const C = { indigo: '#6366f1', card: 'rgba(255,255,255,0.03)', border: 'rgba(99,102,241,0.15)' };

export default function DatabasePreview() {
  const [tables, setTables] = useState([]);
  const [activeTable, setActiveTable] = useState(null);
  const [sampleData, setSampleData] = useState([]);
  const [loading, setLoading] = useState(false);
  const [accessDenied, setAccessDenied] = useState(false);

  useEffect(() => {
    axios.get(`${API}/db/tables`)
      .then(res => {
        setTables(res.data);
        if (res.data.length > 0) {
          fetchSample(res.data[0]);
        }
      })
      .catch(err => {
        if (err.response?.status === 403) {
          setAccessDenied(true);
        } else {
          console.error("Failed to load tables:", err);
        }
      });
  }, []);

  const fetchSample = (tableName) => {
    setActiveTable(tableName);
    setLoading(true);
    axios.get(`${API}/db/sample?table=${tableName}`)
      .then(res => setSampleData(res.data))
      .catch(err => console.error("Failed to load sample data:", err))
      .finally(() => setLoading(false));
  };

  if (accessDenied) {
    return (
      <div style={{ padding: 32, fontFamily: 'Inter,sans-serif', display: 'flex', alignItems: 'center', justifyContent: 'center', minHeight: '60vh' }}>
        <div style={{ textAlign: 'center', maxWidth: 400 }}>
          <div style={{ width: 64, height: 64, borderRadius: 16, background: 'rgba(239,68,68,0.1)', border: '1px solid rgba(239,68,68,0.2)', display: 'inline-flex', alignItems: 'center', justifyContent: 'center', marginBottom: 20 }}>
            <span className="material-symbols-outlined" style={{ fontSize: 32, color: '#ef4444' }}>lock</span>
          </div>
          <h2 style={{ color: '#fff', fontSize: 22, fontWeight: 800, marginBottom: 8 }}>Admin Access Required</h2>
          <p style={{ color: 'rgba(255,255,255,0.5)', fontSize: 14, lineHeight: 1.6 }}>
            Database preview is restricted to administrators. Contact your organization admin for access.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div style={{ padding: 32, fontFamily: 'Inter,sans-serif', display: 'flex', flexDirection: 'column', gap: 24, color: '#fff' }}>
      
      {/* Top Explanations & Relationships Section */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
        <div style={{ background: C.card, border: `1px solid ${C.border}`, borderRadius: 16, padding: 24, backdropFilter: 'blur(10px)' }}>
          <h3 style={{ fontSize: 16, fontWeight: 700, marginBottom: 12, display: 'flex', alignItems: 'center', gap: 8 }}>
            <span className="material-symbols-outlined" style={{ color: C.indigo, fontSize: 20 }}>database</span>
            Database Architecture
          </h3>
          <ul style={{ color: 'rgba(255,255,255,0.6)', fontSize: 13, lineHeight: 1.6, paddingLeft: 20, margin: 0 }}>
            <li><b>Users stored once</b> (no duplication)</li>
            <li><b>Sessions</b> group activity</li>
            <li><b>Events</b> store detailed behavior</li>
            <li><b>Metrics and status</b> are derived analytically</li>
          </ul>
        </div>

        <div style={{ background: C.card, border: `1px solid ${C.border}`, borderRadius: 16, padding: 24, backdropFilter: 'blur(10px)' }}>
          <h3 style={{ fontSize: 16, fontWeight: 700, marginBottom: 12, display: 'flex', alignItems: 'center', gap: 8 }}>
            <span className="material-symbols-outlined" style={{ color: C.indigo, fontSize: 20 }}>schema</span>
            Key Relationships
          </h3>
          <div style={{ background: 'rgba(0,0,0,0.2)', padding: 16, borderRadius: 8, fontFamily: 'monospace', fontSize: 13, color: 'rgba(255,255,255,0.7)', display: 'flex', flexDirection: 'column', gap: 8 }}>
            <div>users → sessions → events</div>
            <div>users → engagement_metrics → retention_status</div>
          </div>
        </div>
      </div>

      {/* Main Layout: Sidebar for tables + Main area for data */}
      <div style={{ display: 'grid', gridTemplateColumns: '250px 1fr', gap: 16 }}>
        
        {/* Tables List */}
        <div style={{ background: C.card, border: `1px solid ${C.border}`, borderRadius: 16, padding: 20, backdropFilter: 'blur(10px)' }}>
          <h4 style={{ fontSize: 14, fontWeight: 600, color: 'rgba(255,255,255,0.5)', marginBottom: 16, textTransform: 'uppercase', letterSpacing: 1 }}>Tables</h4>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            {tables.map(table => (
              <button 
                key={table}
                onClick={() => fetchSample(table)}
                style={{ 
                  textAlign: 'left', 
                  padding: '10px 14px', 
                  background: activeTable === table ? 'rgba(99,102,241,0.2)' : 'transparent',
                  border: activeTable === table ? `1px solid ${C.indigo}` : '1px solid transparent',
                  color: activeTable === table ? '#fff' : 'rgba(255,255,255,0.6)',
                  borderRadius: 8,
                  cursor: 'pointer',
                  fontSize: 14,
                  fontWeight: activeTable === table ? 600 : 400,
                  transition: 'all 0.2s'
                }}
              >
                {table}
              </button>
            ))}
          </div>
        </div>

        {/* Sample Data Table */}
        <div style={{ background: C.card, border: `1px solid ${C.border}`, borderRadius: 16, padding: 24, backdropFilter: 'blur(10px)', overflowX: 'auto' }}>
          <h4 style={{ fontSize: 16, fontWeight: 700, marginBottom: 16 }}>
            Sample Data: <span style={{ color: C.indigo }}>{activeTable}</span>
          </h4>
          
          {loading ? (
             <div style={{ padding: 40, textAlign: 'center', color: 'rgba(255,255,255,0.4)' }}>Loading sample...</div>
          ) : sampleData.length === 0 ? (
            <div style={{ padding: 40, textAlign: 'center', color: 'rgba(255,255,255,0.4)' }}>No data available in this table.</div>
          ) : (
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 13 }}>
              <thead>
                <tr style={{ borderBottom: `1px solid ${C.border}`, background: 'rgba(0,0,0,0.2)' }}>
                  {Object.keys(sampleData[0]).map(key => (
                    <th key={key} style={{ padding: '12px 16px', textAlign: 'left', color: 'rgba(255,255,255,0.6)', fontWeight: 600, whiteSpace: 'nowrap' }}>{key}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {sampleData.map((row, i) => (
                  <tr key={i} style={{ borderBottom: `1px solid rgba(255,255,255,0.05)` }}>
                    {Object.values(row).map((val, j) => (
                      <td key={j} style={{ padding: '12px 16px', color: 'rgba(255,255,255,0.8)', whiteSpace: 'nowrap', maxWidth: 200, overflow: 'hidden', textOverflow: 'ellipsis' }}>
                        {val === null ? <span style={{ color: 'rgba(255,255,255,0.2)' }}>null</span> : String(val)}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>

    </div>
  );
}
