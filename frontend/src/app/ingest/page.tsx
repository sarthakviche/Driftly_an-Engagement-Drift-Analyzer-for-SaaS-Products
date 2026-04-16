"use client";

import { CSVUploader } from "@/components/CSVUploader";

export default function IngestPage() {
  return (
    <div className="max-w-3xl mx-auto space-y-8 py-8">
      <div>
        <h1 className="text-2xl font-bold text-surface-900">Data Ingestion</h1>
        <p className="text-surface-500 mt-1">
          Upload raw behavioral data to trigger engagement analysis.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        <div className="space-y-6">
          <section className="space-y-4">
            <h2 className="text-lg font-semibold text-surface-800">1. Upload Events & Sessions</h2>
            <CSVUploader />
          </section>

          <div className="p-5 rounded-xl bg-brand-50 border border-brand-100">
            <h3 className="text-sm font-semibold text-brand-800">Expected CSV Format</h3>
            <div className="mt-4 space-y-3">
              <div>
                <p className="text-xs font-bold text-brand-600 uppercase">sessions.csv</p>
                <code className="block mt-1 text-[10px] text-brand-700 bg-white/50 p-2 rounded border border-brand-100">
                  user_id,session_start,session_end,duration
                </code>
              </div>
              <div>
                <p className="text-xs font-bold text-brand-600 uppercase">events.csv</p>
                <code className="block mt-1 text-[10px] text-brand-700 bg-white/50 p-2 rounded border border-brand-100">
                  user_id,event_type,timestamp
                </code>
              </div>
            </div>
          </div>
        </div>

        <div className="space-y-6">
          <section className="space-y-4 text-sm text-surface-600 leading-relaxed">
            <h2 className="text-lg font-semibold text-surface-800">How Ingestion Works</h2>
            <p>
              Once files are uploaded, the backend validates and stores them in the 
              PostgreSQL database. 
            </p>
            <p>
              To see the updated results, you must head back to the <strong className="text-surface-900">Dashboard</strong> 
              and click <strong className="text-surface-900">Run Jobs</strong>. This will trigger the SQL 
              aggregation pipeline:
            </p>
            <ol className="list-decimal list-inside space-y-2 pl-2">
              <li>
                <span className="font-medium text-surface-800">Metric Computation:</span> 
                Groups sessions/events into weekly and daily windows.
              </li>
              <li>
                <span className="font-medium text-surface-800">Drift Detection:</span> 
                Compares the most recent week to the previous one to calculate drift scores.
              </li>
            </ol>
            <div className="mt-6 p-4 border border-surface-200 rounded-lg bg-surface-50 italic">
              "Engagement drift is a leading indicator of churn. By the time a user stops logging in, 
              it's often too late. Drift detection allows for proactive intervention."
            </div>
          </section>
        </div>
      </div>
    </div>
  );
}
