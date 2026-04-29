import React, { useState, useEffect } from 'react';

export default function Ingestion() {
  const [orgName, setOrgName] = useState('Loading...');
  const [file, setFile] = useState(null);
  const [mode, setMode] = useState('replace');
  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetch('http://127.0.0.1:8000/auth/me', {
      headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
    })
      .then(res => res.json())
      .then(data => {
        if (data.org_name) setOrgName(data.org_name);
      })
      .catch(err => console.error("Error fetching org", err));
  }, []);

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      const selected = e.target.files[0];
      if (selected.type !== 'text/csv' && !selected.name.endsWith('.csv')) {
        setStatus({ type: 'error', message: 'Please upload a valid CSV file.' });
        setFile(null);
      } else {
        setFile(selected);
        setStatus(null);
      }
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setStatus({ type: 'error', message: 'No file selected.' });
      return;
    }

    setLoading(true);
    setStatus(null);

    const formData = new FormData();
    formData.append('file', file);
    formData.append('mode', mode);

    try {
      const response = await fetch('http://127.0.0.1:8000/ingest/csv', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: formData
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Failed to ingest data');
      }

      setStatus({ 
        type: 'success', 
        message: `Successfully ingested ${data.records_ingested} records and registered ${data.users_created} new users. All ML predictions and metrics have been recomputed.` 
      });
      setFile(null);
    } catch (err) {
      setStatus({ type: 'error', message: err.message });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-8 pb-32">
      <div className="mb-8 p-6 rounded-2xl flex items-center justify-between"
        style={{ background: 'linear-gradient(135deg, rgba(99,102,241,0.1), rgba(139,92,246,0.1))', border: '1px solid rgba(99,102,241,0.2)' }}>
        <div>
          <h2 style={{ color: '#fff', fontSize: 24, fontWeight: 800, fontFamily: 'Inter, sans-serif' }}>Data Ingestion Pipeline</h2>
          <p style={{ color: 'rgba(255,255,255,0.6)', marginTop: 8, fontSize: 14 }}>
            Ingesting data for organization: <span style={{ color: '#8b5cf6', fontWeight: 600 }}>{orgName}</span>
          </p>
        </div>
        <div style={{ width: 48, height: 48, borderRadius: '50%', background: 'linear-gradient(135deg, #6366f1, #8b5cf6)', display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 8px 16px rgba(99,102,241,0.3)' }}>
          <span className="material-symbols-outlined text-white" style={{ fontSize: 24 }}>database</span>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        {/* Upload Section */}
        <div className="p-6 rounded-2xl" style={{ background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.05)' }}>
          <h3 style={{ color: '#fff', fontSize: 18, fontWeight: 700, marginBottom: 16 }}>1. Upload Dataset</h3>
          
          <label className="block w-full cursor-pointer">
            <div className="p-10 rounded-xl flex flex-col items-center justify-center transition-all duration-300 hover:bg-opacity-80"
              style={{ background: 'rgba(99,102,241,0.05)', border: '2px dashed rgba(99,102,241,0.3)', minHeight: 200 }}>
              <span className="material-symbols-outlined mb-4" style={{ fontSize: 48, color: file ? '#22c55e' : '#6366f1' }}>
                {file ? 'check_circle' : 'upload_file'}
              </span>
              <span style={{ color: '#fff', fontWeight: 600 }}>
                {file ? file.name : 'Click or drag CSV file here'}
              </span>
              {!file && <span style={{ color: 'rgba(255,255,255,0.4)', fontSize: 13, marginTop: 8 }}>Format: user_id, session_id, event_type, ...</span>}
            </div>
            <input type="file" accept=".csv" className="hidden" onChange={handleFileChange} />
          </label>
        </div>

        {/* Configuration Section */}
        <div className="p-6 rounded-2xl" style={{ background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.05)' }}>
          <h3 style={{ color: '#fff', fontSize: 18, fontWeight: 700, marginBottom: 16 }}>2. Data Behavior</h3>
          
          <div className="space-y-4">
            <label className="flex items-start gap-4 p-4 rounded-xl cursor-pointer transition-all"
              style={{ 
                background: mode === 'replace' ? 'rgba(239,68,68,0.1)' : 'rgba(255,255,255,0.02)',
                border: mode === 'replace' ? '1px solid rgba(239,68,68,0.4)' : '1px solid rgba(255,255,255,0.1)'
              }}
                          onClick={() => {
                if (window.confirm('This will DELETE all existing analytics, events, and sessions for this organization. Are you sure?')) {
                  setMode('replace');
                }
              }}>
              <div className="mt-1">
                <div style={{ width: 20, height: 20, borderRadius: '50%', border: mode === 'replace' ? '6px solid #ef4444' : '2px solid rgba(255,255,255,0.3)' }} />
              </div>
              <div>
                <div style={{ color: '#fff', fontWeight: 600, fontSize: 15 }}>Replace Existing Data (Destructive)</div>
                <div style={{ color: 'rgba(255,255,255,0.5)', fontSize: 13, marginTop: 4, lineHeight: 1.5 }}>
                  Warning: This will <strong>delete all existing analytics, events, and sessions</strong> for {orgName} before ingesting the new file. Use this for fresh data syncing.
                </div>
              </div>
            </label>

            <label className="flex items-start gap-4 p-4 rounded-xl cursor-pointer transition-all"
              style={{ 
                background: mode === 'append' ? 'rgba(34,197,94,0.1)' : 'rgba(255,255,255,0.02)',
                border: mode === 'append' ? '1px solid rgba(34,197,94,0.4)' : '1px solid rgba(255,255,255,0.1)'
              }}
              onClick={() => setMode('append')}>
              <div className="mt-1">
                <div style={{ width: 20, height: 20, borderRadius: '50%', border: mode === 'append' ? '6px solid #22c55e' : '2px solid rgba(255,255,255,0.3)' }} />
              </div>
              <div>
                <div style={{ color: '#fff', fontWeight: 600, fontSize: 15 }}>Append to Existing Data</div>
                <div style={{ color: 'rgba(255,255,255,0.5)', fontSize: 13, marginTop: 4, lineHeight: 1.5 }}>
                  Safely adds new records to your existing database. Existing records are kept intact.
                </div>
              </div>
            </label>
          </div>
        </div>
      </div>

      {/* Action Bar */}
      <div className="mt-8 flex flex-col items-center">
        <button 
          onClick={handleUpload}
          disabled={loading || !file}
          className="flex items-center gap-3 px-8 py-4 rounded-xl font-bold transition-all transform hover:scale-105 active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none"
          style={{ 
            background: 'linear-gradient(135deg, #6366f1, #8b5cf6)', 
            color: '#fff', 
            fontSize: 16,
            boxShadow: '0 10px 25px rgba(99,102,241,0.4)',
            border: 'none'
          }}>
          {loading ? (
            <>
              <span className="material-symbols-outlined animate-spin">refresh</span>
              Processing Pipeline...
            </>
          ) : (
            <>
              <span className="material-symbols-outlined">rocket_launch</span>
              Start Data Ingestion
            </>
          )}
        </button>

        {status && (
          <div className="mt-6 p-4 rounded-xl w-full max-w-2xl flex items-start gap-3 animate-fade-in"
            style={{ 
              background: status.type === 'error' ? 'rgba(239,68,68,0.1)' : 'rgba(34,197,94,0.1)',
              border: status.type === 'error' ? '1px solid rgba(239,68,68,0.3)' : '1px solid rgba(34,197,94,0.3)'
            }}>
            <span className="material-symbols-outlined" style={{ color: status.type === 'error' ? '#ef4444' : '#22c55e' }}>
              {status.type === 'error' ? 'error' : 'check_circle'}
            </span>
            <div>
              <div style={{ color: status.type === 'error' ? '#ef4444' : '#22c55e', fontWeight: 600 }}>
                {status.type === 'error' ? 'Ingestion Failed' : 'Ingestion Successful'}
              </div>
              <div style={{ color: 'rgba(255,255,255,0.7)', fontSize: 14, marginTop: 4 }}>
                {status.message}
              </div>
            </div>
          </div>
        )}

        <div className="mt-8 p-4 rounded-xl max-w-3xl w-full" style={{ background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.05)' }}>
          <div className="flex items-center gap-2 mb-2">
            <span className="material-symbols-outlined" style={{ fontSize: 18, color: '#a855f7' }}>info</span>
            <span style={{ color: '#fff', fontWeight: 600, fontSize: 14 }}>System Data Flow</span>
          </div>
          <div style={{ color: 'rgba(255,255,255,0.5)', fontSize: 13, lineHeight: 1.6 }}>
            The ingestion pipeline executes automatically: 
            <span style={{ color: '#6366f1', margin: '0 4px' }}>CSV Upload</span> → 
            <span style={{ color: '#6366f1', margin: '0 4px' }}>Database Update</span> → 
            <span style={{ color: '#6366f1', margin: '0 4px' }}>Metrics Recomputed</span> → 
            <span style={{ color: '#6366f1', margin: '0 4px' }}>ML Runs</span> → 
            <span style={{ color: '#6366f1', margin: '0 4px' }}>Dashboard Updated</span>. 
            No manual refresh is required.
          </div>
        </div>
      </div>
    </div>
  );
}
