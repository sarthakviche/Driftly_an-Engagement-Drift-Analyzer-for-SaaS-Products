import os
import sys
import pickle
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from backend.database import SessionLocal, engine
from sqlalchemy import inspect, text
from backend import models

ML_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'ml')
MODEL_PATH = os.path.join(ML_DIR, 'model.pkl')
ENC_PATH = os.path.join(ML_DIR, 'encoders.pkl')

def load_ml():
    with open(MODEL_PATH, 'rb') as f:
        model = pickle.load(f)
    with open(ENC_PATH, 'rb') as f:
        enc = pickle.load(f)
    return model, enc

def run():
    model, enc = load_ml()
    db = SessionLocal()
    try:
        # Ensure DB has new columns (if app server hasn't run migrations)
        insp = inspect(engine)
        cols = [c['name'] for c in insp.get_columns('retention_status')] if 'retention_status' in insp.get_table_names() else []
        with engine.connect() as conn:
            if 'churn_probability' not in cols:
                try:
                    conn.execute(text('ALTER TABLE retention_status ADD COLUMN IF NOT EXISTS churn_probability FLOAT'))
                except Exception:
                    pass
            if 'shap_explanation' not in cols:
                try:
                    conn.execute(text("ALTER TABLE retention_status ADD COLUMN IF NOT EXISTS shap_explanation JSON"))
                except Exception:
                    pass

        users = db.query(models.User).all()
        if not users:
            print('no users found')
            return

        rows = []
        user_map = {}
        now = datetime.utcnow()
        for u in users:
            tenure = (now - (u.created_at or now)).days
            last_event = db.query(models.Event).filter(models.Event.user_id == u.id).order_by(models.Event.timestamp.desc()).first()
            days_since_last = (now - last_event.timestamp).days if last_event and last_event.timestamp else 9999
            since_30 = now - timedelta(days=30)
            usage_freq = db.query(models.Session).filter(models.Session.user_id == u.id, models.Session.start_time >= since_30).count()
            support_calls = db.query(models.Event).filter(models.Event.user_id == u.id, models.Event.event_type.ilike('%support%')).count() or 0
            payment_delay = db.query(models.Event).filter(models.Event.user_id == u.id, models.Event.event_type.ilike('%payment%')).count() or 0

            row = {
                'Age': 0,
                'Gender': '',
                'Tenure': tenure,
                'Usage Frequency': usage_freq,
                'Support Calls': support_calls,
                'Payment Delay': payment_delay,
                'Subscription Type': '',
                'Contract Length': '',
                'Total Spend': 0.0,
                'days_since_last_interaction': days_since_last
            }
            user_map[len(rows)] = u.id
            rows.append(row)

        df = pd.DataFrame(rows)

        cat_cols = enc.get('columns') or []
        ord_enc = enc.get('ordinal')
        if cat_cols and ord_enc is not None:
            for c in cat_cols:
                if c not in df.columns:
                    df[c] = ''
            df[cat_cols] = ord_enc.transform(df[cat_cols].fillna(''))

        probs = model.predict_proba(df)[:, 1]

        try:
            import shap
            explainer = shap.TreeExplainer(model)
            shap_vals = explainer.shap_values(df)
        except Exception:
            shap_vals = None

        updated = 0
        for idx, prob in enumerate(probs):
            uid = user_map[idx]
            top_reasons = []
            if shap_vals is not None:
                try:
                    sv = shap_vals[1] if isinstance(shap_vals, list) and len(shap_vals) > 1 else shap_vals
                    row_shap = sv[idx]
                    abs_idx = list(enumerate(np.abs(row_shap)))
                    abs_idx.sort(key=lambda x: x[1], reverse=True)
                    for i, _ in abs_idx[:3]:
                        feat = df.columns[i]
                        impact = float(row_shap[i])
                        top_reasons.append({'feature': feat, 'impact': impact})
                except Exception:
                    top_reasons = []

            explanation = {'top_reasons': top_reasons}

            status = db.query(models.RetentionStatus).filter(models.RetentionStatus.user_id == uid).first()
            if not status:
                status = models.RetentionStatus(user_id=uid)
                db.add(status)

            status.churn_probability = float(prob)
            status.shap_explanation = explanation
            status.last_updated = datetime.utcnow()
            db.commit()
            updated += 1

        print('updated', updated)
    finally:
        db.close()

if __name__ == '__main__':
    run()
