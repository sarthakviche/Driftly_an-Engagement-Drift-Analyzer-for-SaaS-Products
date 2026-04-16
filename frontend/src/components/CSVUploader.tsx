"use client";

import { useState, useCallback } from "react";
import { api, type IngestCSVResult } from "@/lib/api";

export function CSVUploader() {
  const [status, setStatus] = useState<"idle" | "loading" | "done" | "error">("idle");
  const [result, setResult] = useState<IngestCSVResult | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [dragOver, setDragOver] = useState(false);

  const upload = useCallback(async (file: File) => {
    setStatus("loading");
    setResult(null);
    setErrorMsg(null);
    try {
      const res = await api.ingestCSV(file);
      setResult(res);
      setStatus("done");
    } catch (err) {
      setErrorMsg(String(err));
      setStatus("error");
    }
  }, []);

  const handleFile = (file: File | undefined) => {
    if (!file) return;
    upload(file);
  };

  return (
    <div className="space-y-4">
      {/* Drop zone */}
      <label
        htmlFor="csv-upload"
        className={`flex flex-col items-center justify-center w-full h-40 border-2 border-dashed rounded-xl cursor-pointer transition-colors ${
          dragOver
            ? "border-brand-400 bg-brand-50"
            : "border-surface-300 hover:border-brand-300 hover:bg-surface-50"
        }`}
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragOver(false);
          handleFile(e.dataTransfer.files[0]);
        }}
      >
        <svg className="w-8 h-8 text-surface-400 mb-2" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
        </svg>
        <p className="text-sm font-medium text-surface-600">Drop CSV here or click to browse</p>
        <p className="text-xs text-surface-400 mt-1">sessions.csv or events.csv</p>
        <input
          id="csv-upload"
          type="file"
          accept=".csv"
          className="sr-only"
          onChange={(e) => handleFile(e.target.files?.[0])}
        />
      </label>

      {/* Loading */}
      {status === "loading" && (
        <div className="flex items-center gap-2 text-sm text-surface-500">
          <svg className="w-4 h-4 animate-spin text-brand-500" fill="none" viewBox="0 0 24 24">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
          </svg>
          Uploading…
        </div>
      )}

      {/* Result */}
      {status === "done" && result && (
        <div className="p-4 bg-active-light rounded-lg text-sm space-y-1">
          <p className="font-semibold text-active">Upload successful</p>
          <p className="text-surface-600">{result.sessions_added} sessions added · {result.events_added} events added</p>
          {result.errors.length > 0 && (
            <details className="mt-2">
              <summary className="cursor-pointer text-xs text-surface-400">{result.errors.length} row errors</summary>
              <ul className="mt-1 space-y-0.5 font-mono text-xs text-surface-500">
                {result.errors.map((e, i) => <li key={i}>{e}</li>)}
              </ul>
            </details>
          )}
        </div>
      )}

      {/* Error */}
      {status === "error" && errorMsg && (
        <div className="p-4 bg-risk-light rounded-lg text-sm">
          <p className="font-semibold text-risk">Upload failed</p>
          <p className="text-surface-600 mt-1">{errorMsg}</p>
        </div>
      )}
    </div>
  );
}
