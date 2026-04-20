import React, { useState } from 'react';
import axios from 'axios';

export default function Data() {
  const [status, setStatus] = useState('System Idle');
  const [message, setMessage] = useState('Ready for next batch processing.');

  const handleFileUpload = (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setStatus('Processing...');
    setMessage('Uploading and calculating insights...');
    
    const formData = new FormData();
    formData.append('file', file);

    axios.post('http://127.0.0.1:8000/ingest/csv', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    .then(res => {
       setStatus('Completed');
       setMessage(`Successfully ingested ${res.data.rows_processed} rows and triggered analytics.`);
    })
    .catch(err => {
       setStatus('Failed');
       const detail = err.response?.data?.detail;
       const errorMsg = Array.isArray(detail) ? 'Missing python-multipart dependency or invalid file' : (detail || 'Upload failed');
       setMessage(errorMsg);
    });
  };

  return (
    <div className="pt-8 space-y-8">
      <div className="grid grid-cols-12 gap-6">
        <div className="col-span-12 lg:col-span-8 bg-surface-container-lowest rounded-xl p-8 transition-all relative overflow-hidden group">
          <div className="relative z-10">
            <h2 className="text-2xl font-bold font-headline mb-2">Ingest New Dataset</h2>
            <p className="text-on-surface-variant font-body mb-8 max-w-md">Upload your CSV exports here to begin the predictive analysis. Computations are triggered automatically.</p>
            
            <label className="border-2 border-dashed border-outline-variant/30 rounded-xl p-12 flex flex-col items-center justify-center bg-surface-container-low/50 hover:bg-surface-container-low transition-colors cursor-pointer group-hover:border-primary/40">
              <div className="w-16 h-16 rounded-full bg-primary-container/10 flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
                <span className="material-symbols-outlined text-primary text-3xl">upload_file</span>
              </div>
              <p className="text-on-surface font-semibold mb-1">Click to upload CSV</p>
              <input type="file" accept=".csv" className="hidden" onChange={handleFileUpload} />
            </label>
          </div>
          <div className="absolute top-0 right-0 w-64 h-64 bg-primary-container/5 rounded-full blur-3xl -mr-20 -mt-20"></div>
        </div>
        
        <div className="col-span-12 lg:col-span-4 flex flex-col gap-6">
          <div className="flex-1 bg-surface-container-lowest rounded-xl p-6 flex flex-col justify-between">
            <div>
              <span className="text-[10px] uppercase tracking-wider text-on-surface-variant font-bold">Current Ingestion Status</span>
              <div className="mt-4 flex items-center gap-3">
                <div className={`w-2 h-2 rounded-full ${status === 'Failed' ? 'bg-error' : status === 'Processing...' ? 'bg-tertiary animate-pulse' : 'bg-secondary'}`}></div>
                <span className="font-headline font-bold text-lg">{status}</span>
              </div>
              <p className="mt-2 text-sm text-on-surface-variant">{message}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
