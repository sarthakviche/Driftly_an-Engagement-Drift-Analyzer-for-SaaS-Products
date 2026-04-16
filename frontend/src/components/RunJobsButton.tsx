"use client";

import { useState } from "react";
import { api } from "@/lib/api";

interface RunJobsButtonProps {
  onComplete?: () => void;
}

export function RunJobsButton({ onComplete }: RunJobsButtonProps) {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<string | null>(null);

  const handleRun = async () => {
    setLoading(true);
    setResult(null);
    try {
      const res = await api.runAllJobs();
      setResult(`✓ ${res.metrics_rows} metric rows · ${res.retention_rows} users classified`);
      onComplete?.();
    } catch (err) {
      setResult(`Error: ${String(err)}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex items-center gap-3">
      <button
        id="run-jobs-btn"
        onClick={handleRun}
        disabled={loading}
        className="btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {loading ? (
          <>
            <svg className="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
            </svg>
            Computing…
          </>
        ) : (
          <>
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
            </svg>
            Recompute Metrics
          </>
        )}
      </button>
      {result && (
        <span className="text-xs text-surface-500">{result}</span>
      )}
    </div>
  );
}
