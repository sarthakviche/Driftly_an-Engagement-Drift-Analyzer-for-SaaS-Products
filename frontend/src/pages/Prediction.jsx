import React, { useState } from 'react';

export default function Prediction() {
  const [formData, setFormData] = useState({
    age: 30,
    gender: 'Male',
    tenure: 12,
    usage_frequency: 10,
    support_calls: 1,
    payment_delay: 2,
    subscription_type: 'Standard',
    contract_length: 'Monthly',
    total_spend: 500.0,
    days_since_last_interaction: 5
  });
  
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleChange = (e) => {
    const { name, value, type } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'number' ? Number(value) : value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const token = localStorage.getItem('token');
      const res = await fetch('http://localhost:8000/ml/predict_churn', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(formData)
      });
      
      if (!res.ok) {
        throw new Error(await res.text());
      }
      
      const data = await res.json();
      setResult(data);
    } catch (err) {
      setError(err.message || 'Failed to get prediction');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-8 pb-32 max-w-4xl mx-auto" style={{ fontFamily: 'Inter,sans-serif' }}>
      <div className="mb-8">
        <h2 style={{ color: '#fff', fontSize: 24, fontWeight: 800, marginBottom: 8 }}>ML Churn Prediction</h2>
        <p style={{ color: 'rgba(255,255,255,0.6)' }}>Test our custom-trained Random Forest model by entering user metrics manually.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2">
          <form onSubmit={handleSubmit} className="p-6 rounded-2xl border" style={{ background: 'rgba(20,20,30,0.5)', borderColor: 'rgba(99,102,241,0.2)' }}>
            <div className="grid grid-cols-2 gap-6">
              
              {/* Age */}
              <div>
                <label className="block text-xs font-bold text-gray-400 mb-2 uppercase tracking-wider">Age</label>
                <input type="number" name="age" value={formData.age} onChange={handleChange} className="w-full bg-gray-900 border border-gray-700 rounded-lg p-3 text-white focus:outline-none focus:border-indigo-500 transition-colors" />
              </div>
              
              {/* Gender */}
              <div>
                <label className="block text-xs font-bold text-gray-400 mb-2 uppercase tracking-wider">Gender</label>
                <select name="gender" value={formData.gender} onChange={handleChange} className="w-full bg-gray-900 border border-gray-700 rounded-lg p-3 text-white focus:outline-none focus:border-indigo-500 transition-colors">
                  <option>Male</option>
                  <option>Female</option>
                </select>
              </div>

              {/* Tenure */}
              <div>
                <label className="block text-xs font-bold text-gray-400 mb-2 uppercase tracking-wider">Tenure (months)</label>
                <input type="number" name="tenure" value={formData.tenure} onChange={handleChange} className="w-full bg-gray-900 border border-gray-700 rounded-lg p-3 text-white focus:outline-none focus:border-indigo-500 transition-colors" />
              </div>

              {/* Usage Frequency */}
              <div>
                <label className="block text-xs font-bold text-gray-400 mb-2 uppercase tracking-wider">Usage Frequency</label>
                <input type="number" name="usage_frequency" value={formData.usage_frequency} onChange={handleChange} className="w-full bg-gray-900 border border-gray-700 rounded-lg p-3 text-white focus:outline-none focus:border-indigo-500 transition-colors" />
              </div>

              {/* Support Calls */}
              <div>
                <label className="block text-xs font-bold text-gray-400 mb-2 uppercase tracking-wider">Support Calls</label>
                <input type="number" name="support_calls" value={formData.support_calls} onChange={handleChange} className="w-full bg-gray-900 border border-gray-700 rounded-lg p-3 text-white focus:outline-none focus:border-indigo-500 transition-colors" />
              </div>

              {/* Payment Delay */}
              <div>
                <label className="block text-xs font-bold text-gray-400 mb-2 uppercase tracking-wider">Payment Delay (days)</label>
                <input type="number" name="payment_delay" value={formData.payment_delay} onChange={handleChange} className="w-full bg-gray-900 border border-gray-700 rounded-lg p-3 text-white focus:outline-none focus:border-indigo-500 transition-colors" />
              </div>

              {/* Subscription Type */}
              <div>
                <label className="block text-xs font-bold text-gray-400 mb-2 uppercase tracking-wider">Subscription Type</label>
                <select name="subscription_type" value={formData.subscription_type} onChange={handleChange} className="w-full bg-gray-900 border border-gray-700 rounded-lg p-3 text-white focus:outline-none focus:border-indigo-500 transition-colors">
                  <option>Basic</option>
                  <option>Standard</option>
                  <option>Premium</option>
                </select>
              </div>

              {/* Contract Length */}
              <div>
                <label className="block text-xs font-bold text-gray-400 mb-2 uppercase tracking-wider">Contract Length</label>
                <select name="contract_length" value={formData.contract_length} onChange={handleChange} className="w-full bg-gray-900 border border-gray-700 rounded-lg p-3 text-white focus:outline-none focus:border-indigo-500 transition-colors">
                  <option>Monthly</option>
                  <option>Quarterly</option>
                  <option>Annual</option>
                </select>
              </div>

              {/* Total Spend */}
              <div>
                <label className="block text-xs font-bold text-gray-400 mb-2 uppercase tracking-wider">Total Spend ($)</label>
                <input type="number" step="0.01" name="total_spend" value={formData.total_spend} onChange={handleChange} className="w-full bg-gray-900 border border-gray-700 rounded-lg p-3 text-white focus:outline-none focus:border-indigo-500 transition-colors" />
              </div>

              {/* Last Interaction */}
              <div>
                <label className="block text-xs font-bold text-gray-400 mb-2 uppercase tracking-wider">Days Since Last Interaction</label>
                <input type="number" name="days_since_last_interaction" value={formData.days_since_last_interaction} onChange={handleChange} className="w-full bg-gray-900 border border-gray-700 rounded-lg p-3 text-white focus:outline-none focus:border-indigo-500 transition-colors" />
              </div>

            </div>

            <button type="submit" disabled={loading} className="mt-8 w-full py-4 rounded-xl text-white font-bold text-lg transition-transform hover:scale-[1.02] active:scale-95 flex items-center justify-center gap-2" style={{ background: 'linear-gradient(135deg,#6366f1,#8b5cf6)', boxShadow: '0 8px 24px rgba(99,102,241,0.25)' }}>
              {loading ? <span className="material-symbols-outlined animate-spin">refresh</span> : <span className="material-symbols-outlined">hub</span>}
              {loading ? 'Predicting...' : 'Predict Churn'}
            </button>
            
            {error && (
              <div className="mt-4 p-4 rounded-lg bg-red-900/30 border border-red-500/50 text-red-200">
                {error}
              </div>
            )}
          </form>
        </div>

        <div>
          {result && (
            <div className="p-8 rounded-2xl border text-center flex flex-col items-center justify-center" style={{ background: 'rgba(20,20,30,0.5)', borderColor: 'rgba(99,102,241,0.2)', minHeight: '100%' }}>
              <h3 className="text-gray-400 font-bold uppercase tracking-widest text-sm mb-6">Prediction Result</h3>
              
              <div className="relative flex items-center justify-center mb-8" style={{ width: 160, height: 160 }}>
                <svg className="absolute inset-0 w-full h-full transform -rotate-90">
                  <circle cx="80" cy="80" r="70" stroke="rgba(255,255,255,0.05)" strokeWidth="12" fill="none" />
                  <circle cx="80" cy="80" r="70" stroke={(result.churn_probability > 0.5) ? '#ef4444' : '#22c55e'} strokeWidth="12" fill="none" strokeDasharray="439.8" strokeDashoffset={439.8 - (result.churn_probability * 439.8)} style={{ transition: 'stroke-dashoffset 1s ease-in-out' }} strokeLinecap="round" />
                </svg>
                <div className="text-center">
                  <div className="text-4xl font-black text-white">{(result.churn_probability * 100).toFixed(1)}%</div>
                  <div className="text-xs font-semibold text-gray-500 mt-1 uppercase tracking-wider">Probability</div>
                </div>
              </div>

              <div className={`px-6 py-3 rounded-full font-black tracking-wider border text-sm ${(result.churn_probability > 0.5) ? 'bg-red-500/10 text-red-500 border-red-500/20' : 'bg-green-500/10 text-green-500 border-green-500/20'} mb-8`}>
                {(result.churn_probability > 0.5) ? 'LIKELY TO CHURN' : 'SAFE'}
              </div>

              {/* Root Cause Analysis section */}
              {result.root_cause && (
                <div className="w-full text-left bg-gradient-to-br from-indigo-900/40 to-purple-900/40 border border-indigo-500/30 rounded-xl p-5 mb-6 shadow-lg relative overflow-hidden">
                  <div className="absolute top-0 left-0 w-1 h-full bg-indigo-500" />
                  <div className="flex items-center gap-2 mb-3">
                    <span className="material-symbols-outlined text-indigo-400">psychology</span>
                    <span className="text-white font-bold tracking-wide">Root Cause Analysis</span>
                  </div>
                  <div className="text-gray-300 text-sm leading-relaxed">
                    {result.root_cause}
                  </div>
                </div>
              )}

              {/* SHAP / Feature Impact */}
              {result.explanation?.top_reasons?.length > 0 && (
                <div className="w-full text-left bg-gray-900/80 border border-gray-800 rounded-xl p-5 shadow-lg">
                  <div className="text-white font-bold text-sm mb-1">Feature Impact Drivers</div>
                  <div className="text-gray-500 text-xs mb-4">Simulated SHAP value explanations</div>
                  <div className="flex flex-col gap-3">
                    {result.explanation.top_reasons.map((reason, idx) => (
                      <div key={idx} className="flex items-center justify-between bg-black/40 rounded-lg p-3 border border-gray-800/50">
                        <span className="text-gray-300 font-semibold text-sm">{reason.feature}</span>
                        <div className="flex items-center gap-2">
                          <span className={`text-xs font-bold px-2 py-1 rounded ${reason.impact > 0 ? 'bg-red-500/10 text-red-400' : 'bg-green-500/10 text-green-400'}`}>
                            {reason.impact > 0 ? '+' : ''}{reason.impact.toFixed(3)}
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
