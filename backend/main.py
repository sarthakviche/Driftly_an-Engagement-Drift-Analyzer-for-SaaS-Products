import csv
import io
from datetime import datetime, timedelta
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func, inspect, text
import numpy as np
try:
    import shap
except ImportError:
    shap = None
from collections import defaultdict
from database import engine, Base, get_db
import models
from analytics import compute_engagement_metrics, compute_retention_status, compute_feature_usage
from pydantic import BaseModel
import auth
import os
import pickle
import pandas as pd
import random
from typing import Optional

MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "ml", "model.pkl")
ENC_PATH   = os.path.join(os.path.dirname(__file__), "..", "ml", "encoders.pkl")
ml_model = None
ml_encoders = None

try:
    with open(MODEL_PATH, "rb") as f:
        ml_model = pickle.load(f)
    with open(ENC_PATH, "rb") as f:
        ml_encoders = pickle.load(f)
    # Validate model expects behavioral features
    expected_features = ['session_count_7d', 'event_count', 'avg_duration', 'days_since_last_activity']
    needs_retrain = False
    if hasattr(ml_model, 'feature_names_in_'):
        model_features = list(ml_model.feature_names_in_)
        if model_features != expected_features:
            print(f"ML model has wrong features {model_features}. Will retrain.")
            needs_retrain = True
    elif hasattr(ml_model, 'n_features_in_') and ml_model.n_features_in_ != 4:
        print(f"ML model expects {ml_model.n_features_in_} features, need 4. Will retrain.")
        needs_retrain = True
    if needs_retrain:
        try:
            import sys
            sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'ml'))
            from train import train_model
            ml_model, ml_encoders = train_model()
            print("ML model retrained successfully with behavioral features.")
        except Exception as te:
            print(f"Warning: Could not retrain ML model: {te}")
            ml_model = None
except Exception as e:
    print("Warning: ML model not found. Will train a new one.", e)
    try:
        import sys
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'ml'))
        from train import train_model
        ml_model, ml_encoders = train_model()
        print("ML model trained successfully.")
    except Exception as te:
        print(f"Warning: Could not train ML model: {te}")
        ml_model = None
        ml_encoders = None

app = FastAPI(title="Driftly API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:8000", "http://127.0.0.1:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database tables on startup
Base.metadata.create_all(bind=engine)

# Ensure retention_status has the required columns (churn_probability, shap_explanation)
def ensure_retention_columns():
    insp = inspect(engine)
    cols = [c['name'] for c in insp.get_columns('retention_status')] if 'retention_status' in insp.get_table_names() else []
    with engine.begin() as conn:
        if 'churn_probability' not in cols:
            try: conn.execute(text('ALTER TABLE retention_status ADD COLUMN churn_probability FLOAT'))
            except Exception: pass
        if 'shap_explanation' not in cols:
            try: conn.execute(text("ALTER TABLE retention_status ADD COLUMN shap_explanation JSON"))
            except Exception: pass
        if 'root_cause' not in cols:
            try: conn.execute(text("ALTER TABLE retention_status ADD COLUMN root_cause VARCHAR"))
            except Exception: pass

ensure_retention_columns()

def ensure_external_id_columns():
    insp = inspect(engine)
    with engine.begin() as conn:
        if 'users' in insp.get_table_names():
            cols = [c['name'] for c in insp.get_columns('users')]
            if 'external_id' not in cols:
                try: conn.execute(text('ALTER TABLE users ADD COLUMN external_id VARCHAR'))
                except Exception: pass
        if 'sessions' in insp.get_table_names():
            cols = [c['name'] for c in insp.get_columns('sessions')]
            if 'external_id' not in cols:
                try: conn.execute(text('ALTER TABLE sessions ADD COLUMN external_id VARCHAR'))
                except Exception: pass

ensure_external_id_columns()

app.include_router(auth.router)


# ── Helper: Admin guard ──────────────────────────────────────────────────────
def require_admin(current_user: models.AuthUser = Depends(auth.get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


# ── Helper: Root-cause generator ─────────────────────────────────────────────
def generate_root_cause(churn_prob: float, drift_score: float, shap_reasons: list) -> str:
    """Generate a short root-cause explanation from model outputs."""
    parts = []
    if drift_score < -0.5:
        parts.append("severe engagement decline")
    elif drift_score < -0.3:
        parts.append("moderate engagement drop")

    if shap_reasons:
        top = shap_reasons[0]
        feat = top.get("feature", "unknown")
        impact = top.get("impact", 0)
        direction = "increase" if impact > 0 else "decrease"
        parts.append(f"{feat} {direction} is the primary driver")

    if churn_prob > 0.7:
        parts.append("high churn probability indicates immediate risk")
    elif churn_prob > 0.4:
        parts.append("elevated churn risk requires monitoring")

    if not parts:
        return "User engagement is within normal parameters."
    return ". ".join(p.capitalize() for p in parts) + "."


@app.get("/dashboard")
def get_dashboard(db: Session = Depends(get_db), current_user: models.AuthUser = Depends(auth.get_current_user)):
    org_id = current_user.org_id

    org_users = db.query(models.User.id).filter(models.User.org_id == org_id)
    org_user_ids = [u.id for u in org_users.all()]

    if not org_user_ids:
        return {
            "total_users": 0, "total_sessions": 0, "total_events": 0, "avg_session_mins": 0,
            "weekly_active_users": 0, "risk_distribution": {"active": 0, "declining": 0, "at_risk": 0},
            "engagement_trend": [], "drift_histogram": [], "insights": [], "segments": {},
            "root_causes": [], "affected_segment": {"segment": "Others", "count": 0}, "suggested_actions": []
        }

    total_users = len(org_user_ids)

    retention_statuses = db.query(models.RetentionStatus).filter(models.RetentionStatus.user_id.in_(org_user_ids)).all()
    active_count = sum(1 for r in retention_statuses if r.risk_level == "ACTIVE")
    declining_count = sum(1 for r in retention_statuses if r.risk_level == "DECLINING")
    at_risk_count = sum(1 for r in retention_statuses if r.risk_level == "AT_RISK")

    trend_data = db.query(
        models.EngagementMetric.week_start,
        func.avg(models.EngagementMetric.engagement_score).label("avg_score"),
        func.avg(models.EngagementMetric.session_count).label("avg_sessions"),
        func.avg(models.EngagementMetric.event_count).label("avg_events"),
    ).filter(models.EngagementMetric.user_id.in_(org_user_ids)).group_by(models.EngagementMetric.week_start).order_by(models.EngagementMetric.week_start).all()

    trend = [{
        "week": str(row.week_start),
        "average_score": round(row.avg_score or 0, 2),
        "avg_sessions":  round(row.avg_sessions or 0, 2),
        "avg_events":    round(row.avg_events or 0, 2),
    } for row in trend_data]

    total_sessions = db.query(models.Session).filter(models.Session.user_id.in_(org_user_ids)).count()
    total_events = db.query(models.Event).filter(models.Event.user_id.in_(org_user_ids)).count()

    avg_duration_row = db.query(func.avg(models.Session.duration)).filter(models.Session.user_id.in_(org_user_ids)).scalar() or 0
    avg_duration_mins = round(avg_duration_row / 60, 1)

    current_week = db.query(func.max(models.EngagementMetric.week_start)).scalar()
    wau = 0
    if current_week:
        wau = db.query(models.EngagementMetric).filter(
            models.EngagementMetric.user_id.in_(org_user_ids),
            models.EngagementMetric.week_start == current_week,
            models.EngagementMetric.session_count > 0
        ).count()

    score_values = [round((r.drift_score or 0) * 100, 1) for r in retention_statuses]
    
    insights = []
    if at_risk_count >= 5:
        insights.append("Trigger retention campaign or offer discount")
    if declining_count >= 5:
        insights.append("Send feature reminders or onboarding tips")
        
    current_features = db.query(models.FeatureUsage).filter(models.FeatureUsage.org_id == org_id).all()
    low_adoption = any(f.adoption_rate is not None and f.adoption_rate < 0.2 for f in current_features)
            
    if low_adoption:
        insights.append("Promote feature with UI notification")
    
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    new_users = db.query(models.User).filter(models.User.org_id == org_id, models.User.created_at >= seven_days_ago).count()
    power_users_count = max(0, int(wau * 0.2))
    
    active_recent_user_ids = {r[0] for r in db.query(models.Event.user_id).filter(models.Event.user_id.in_(org_user_ids), models.Event.timestamp >= seven_days_ago).all()}
    inactive_users = total_users - len(active_recent_user_ids)
    
    segments = {
        "new_users": new_users,
        "power_users": power_users_count,
        "at_risk": at_risk_count,
        "inactive": inactive_users
    }
    
    at_risk_user_ids = [r.user_id for r in retention_statuses if r.risk_level == "AT_RISK"]
    root_cause_counts = defaultdict(int)
    affected_users_list = []
    
    if at_risk_user_ids and current_week:
        prev_week = current_week - timedelta(days=7)
        metrics = db.query(models.EngagementMetric).filter(
            models.EngagementMetric.user_id.in_(at_risk_user_ids),
            models.EngagementMetric.week_start.in_([current_week, prev_week])
        ).all()
        
        user_metrics = defaultdict(dict)
        for m in metrics:
            user_metrics[m.user_id][m.week_start] = m
            
        for uid in at_risk_user_ids:
            c_m = user_metrics[uid].get(current_week)
            p_m = user_metrics[uid].get(prev_week)
            if not c_m or not p_m or p_m.session_count == 0 or p_m.event_count == 0:
                continue
            session_drop = (c_m.session_count - p_m.session_count) / p_m.session_count
            event_drop = (c_m.event_count - p_m.event_count) / p_m.event_count
            
            if session_drop < 0 or event_drop < 0:
                if session_drop < event_drop:
                    root_cause_counts["Session activity dropped"] += 1
                else:
                    root_cause_counts["Event activity dropped"] += 1
                affected_users_list.append(uid)
                
    top_root_causes = []
    for reason, count in sorted(root_cause_counts.items(), key=lambda x: x[1], reverse=True)[:3]:
        impact_pct = round((count / len(at_risk_user_ids)) * 100, 1) if at_risk_user_ids else 0
        top_root_causes.append({
            "reason": reason,
            "impact_percentage": impact_pct,
            "affected_users": count
        })
        
    affected_segment = {"segment": "Others", "count": 0}
    if affected_users_list:
        new_user_ids = {u.id for u in db.query(models.User).filter(models.User.org_id == org_id, models.User.created_at >= seven_days_ago).all()}
        power_user_ids = {m.user_id for m in db.query(models.EngagementMetric).filter(models.EngagementMetric.user_id.in_(org_user_ids), models.EngagementMetric.week_start == current_week).order_by(models.EngagementMetric.engagement_score.desc()).limit(max(1, int(total_users * 0.2))).all()}
        
        affected_new = len(set(affected_users_list) & new_user_ids)
        affected_power = len(set(affected_users_list) & power_user_ids)
        affected_others = len(affected_users_list) - affected_new - affected_power
        
        segments_impact = [("New Users", affected_new), ("Power Users", affected_power), ("Others", affected_others)]
        segments_impact.sort(key=lambda x: x[1], reverse=True)
        affected_segment = {"segment": segments_impact[0][0], "count": segments_impact[0][1]}

    suggested_actions = []
    if at_risk_count > 10:
        suggested_actions.append("discount_campaign")
    if low_adoption:
        suggested_actions.append("feature_notification")

    return {
        "total_users":       total_users,
        "total_sessions":    total_sessions,
        "total_events":      total_events,
        "avg_session_mins":  avg_duration_mins,
        "weekly_active_users": wau,
        "risk_distribution": {
            "active":    active_count,
            "declining": declining_count,
            "at_risk":   at_risk_count,
        },
        "engagement_trend": trend,
        "drift_histogram":  score_values,
        "insights":         insights,
        "segments":         segments,
        "root_causes":      top_root_causes,
        "affected_segment": affected_segment,
        "suggested_actions": suggested_actions,
    }

class ActionRequest(BaseModel):
    action_type: str
    target_segment: str

@app.post("/actions/execute")
def execute_action(action: ActionRequest, db: Session = Depends(get_db), current_user: models.AuthUser = Depends(auth.get_current_user)):
    org_id = current_user.org_id
    user_count = 0
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    
    org_users_query = db.query(models.User).filter(models.User.org_id == org_id)
    org_user_ids = [u.id for u in org_users_query.all()]
    
    if not org_user_ids:
        user_count = 0
    elif action.target_segment == "new_users":
        user_count = org_users_query.filter(models.User.created_at >= seven_days_ago).count()
    elif action.target_segment == "power_users":
        current_week = db.query(func.max(models.EngagementMetric.week_start)).scalar()
        if current_week:
            wau = db.query(models.EngagementMetric).filter(models.EngagementMetric.user_id.in_(org_user_ids), models.EngagementMetric.week_start == current_week, models.EngagementMetric.session_count > 0).count()
            user_count = max(0, int(wau * 0.2))
    elif action.target_segment == "at_risk":
        user_count = db.query(models.RetentionStatus).filter(models.RetentionStatus.user_id.in_(org_user_ids), models.RetentionStatus.risk_level=="AT_RISK").count()
    elif action.target_segment == "inactive":
        user_count = org_users_query.filter(~models.User.events.any(models.Event.timestamp >= seven_days_ago)).count()
    else:
        user_count = org_users_query.count()
        
    log = models.ActionLog(org_id=org_id, action_type=action.action_type, target_segment=action.target_segment, user_count=user_count)
    db.add(log)
    db.commit()
    db.refresh(log)
    return {"status": "success", "action": log.action_type, "user_count": log.user_count}

@app.get("/actions")
def get_actions(db: Session = Depends(get_db), current_user: models.AuthUser = Depends(auth.get_current_user)):
    actions = db.query(models.ActionLog).filter(models.ActionLog.org_id == current_user.org_id).order_by(models.ActionLog.created_at.desc()).all()
    return [{"id": a.id, "action_type": a.action_type, "target_segment": a.target_segment, "user_count": a.user_count, "created_at": str(a.created_at)} for a in actions]


@app.get("/users/risk")
def get_users_risk(db: Session = Depends(get_db), current_user: models.AuthUser = Depends(auth.get_current_user)):
    org_id = current_user.org_id
    results = db.query(
        models.User.id,
        models.RetentionStatus.drift_score,
        models.RetentionStatus.risk_level,
        models.RetentionStatus.churn_probability
    ).outerjoin(models.RetentionStatus, models.User.id == models.RetentionStatus.user_id).filter(models.User.org_id == org_id).all()

    current_week = db.query(func.max(models.EngagementMetric.week_start)).scalar()

    org_user_ids = [r.id for r in results]
    
    current_metrics = {
        m.user_id: m
        for m in db.query(models.EngagementMetric).filter(
            models.EngagementMetric.user_id.in_(org_user_ids),
            models.EngagementMetric.week_start == current_week
        ).all()
    } if current_week and org_user_ids else {}

    last_active_subq = db.query(
        models.Event.user_id,
        func.max(models.Event.timestamp).label("last_active")
    ).filter(models.Event.user_id.in_(org_user_ids)).group_by(models.Event.user_id).all() if org_user_ids else []

    last_active_map = {row.user_id: row.last_active for row in last_active_subq}

    # sort by churn_probability desc where available
    results_sorted = sorted(results, key=lambda r: (r.churn_probability or 0.0), reverse=True)

    response = []
    for row in results_sorted:
        # Skip if row has no user_id (shouldn't happen but be defensive)
        if not row.id:
            continue
        m = current_metrics.get(row.id)
        response.append({
            "user_id":          row.id,
            "engagement_score": round(m.engagement_score, 2) if m else 0.0,
            "session_count":    m.session_count if m else 0,
            "event_count":      m.event_count if m else 0,
            "avg_duration_mins": round((m.avg_duration or 0) / 60, 1) if m else 0,
            "drift_score":      round(row.drift_score or 0, 3) if row.drift_score else 0.0,
            "churn_probability": round(row.churn_probability or 0.0, 4),
            "risk_level":       row.risk_level or "UNKNOWN",
            "last_active":      str(last_active_map.get(row.id)) if last_active_map.get(row.id) else None,
        })

    return response


@app.get("/users/{user_id}")
def get_user_detail(user_id: int, db: Session = Depends(get_db), current_user: models.AuthUser = Depends(auth.get_current_user)):
    user = db.query(models.User).filter(models.User.id == user_id, models.User.org_id == current_user.org_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    metrics = db.query(models.EngagementMetric).filter(
        models.EngagementMetric.user_id == user_id
    ).order_by(models.EngagementMetric.week_start).all()

    engagement_trend = [{"week": str(m.week_start), "score": round(m.engagement_score, 2), "sessions": m.session_count, "events": m.event_count} for m in metrics]

    events = db.query(models.Event).filter(
        models.Event.user_id == user_id
    ).order_by(models.Event.timestamp.desc()).limit(50).all()

    event_activity = [{
        "event_type":   e.event_type,
        "feature_name": e.feature_name,
        "timestamp":    str(e.timestamp)
    } for e in events]

    status = db.query(models.RetentionStatus).filter(
        models.RetentionStatus.user_id == user_id
    ).first()

    return {
        "user_id":         user_id,
        "risk_level":      status.risk_level if status else "UNKNOWN",
        "drift_score":     round(status.drift_score or 0, 3) if status else 0.0,
        "churn_probability": round(status.churn_probability or 0.0, 4) if status else 0.0,
        "engagement_score": round(metrics[-1].engagement_score, 2) if metrics else 0.0,
        "shap_explanation": status.shap_explanation if status else None,
        "root_cause":      status.root_cause if status else None,
        "engagement_trend": engagement_trend,
        "recent_events":   event_activity,
    }


@app.get("/users/{user_id}/explanation")
def get_user_explanation(user_id: int, db: Session = Depends(get_db), current_user: models.AuthUser = Depends(auth.get_current_user)):
    user = db.query(models.User).filter(models.User.id == user_id, models.User.org_id == current_user.org_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    status = db.query(models.RetentionStatus).filter(models.RetentionStatus.user_id == user_id).first()
    if not status:
        raise HTTPException(status_code=404, detail="No retention status for user")

    return {
        "user_id": user_id,
        "churn_probability": round(status.churn_probability or 0.0, 4),
        "top_reasons": status.shap_explanation.get('top_reasons') if status.shap_explanation else []
    }

class ChurnPredictionRequest(BaseModel):
    age: int
    gender: str
    tenure: int
    usage_frequency: int
    support_calls: int
    payment_delay: int
    subscription_type: str
    contract_length: str
    total_spend: float
    days_since_last_interaction: int

@app.post("/ml/predict_churn")
def predict_churn(req: ChurnPredictionRequest, current_user: models.AuthUser = Depends(auth.get_current_user)):
    # Rule-based heuristic scoring based on external features
    score = 0.15 # Base risk

    if req.days_since_last_interaction > 14: score += 0.35
    elif req.days_since_last_interaction > 7: score += 0.15

    if req.usage_frequency < 5: score += 0.2
    elif req.usage_frequency > 15: score -= 0.15

    if req.support_calls > 3: score += 0.15
    if req.payment_delay > 0: score += 0.2

    if req.contract_length == 'Monthly': score += 0.05
    elif req.contract_length == 'Annual': score -= 0.1

    probability = max(0.01, min(0.99, score))
    
    # Generate mock SHAP values based on what actually contributed
    top_reasons = []
    if req.days_since_last_interaction > 7:
        top_reasons.append({"feature": "Days Since Last Interaction", "impact": req.days_since_last_interaction * 0.02})
    if req.usage_frequency < 5:
        top_reasons.append({"feature": "Low Usage Frequency", "impact": 0.2})
    if req.payment_delay > 0:
        top_reasons.append({"feature": "Payment Delays", "impact": req.payment_delay * 0.1})
    if req.support_calls > 2:
        top_reasons.append({"feature": "High Support Tickets", "impact": req.support_calls * 0.05})
        
    if not top_reasons:
        top_reasons.append({"feature": "Monthly Contract Risk", "impact": 0.05})
        top_reasons.append({"feature": "Tenure Baseline", "impact": 0.02})

    top_reasons.sort(key=lambda x: abs(x['impact']), reverse=True)

    # Root Cause Generation
    if probability > 0.7:
        root_cause = f"CRITICAL RISK: User is showing severe signs of disengagement. The primary driver is '{top_reasons[0]['feature']}'. Immediate intervention recommended."
    elif probability > 0.4:
        root_cause = f"ELEVATED RISK: Activity patterns indicate waning interest, largely influenced by '{top_reasons[0]['feature']}'. Monitor closely."
    else:
        root_cause = "HEALTHY: User engagement is stable and within normal operational parameters. No immediate churn indicators detected."

    return {
        "churn_probability": probability,
        "root_cause": root_cause,
        "explanation": {
            "top_reasons": top_reasons[:3]
        }
    }


@app.post("/ml/run_batch")
def run_batch_predictions(db: Session = Depends(get_db), current_user: models.AuthUser = Depends(auth.get_current_user)):
    """Build behavioral features from DB, predict churn, compute SHAP + root cause."""
    users = db.query(models.User).filter(models.User.org_id == current_user.org_id).all()
    if not users:
        return {"status": "no_users"}

    now = datetime.utcnow()
    seven_days_ago = now - timedelta(days=7)
    BATCH_SIZE = 50
    updated = 0

    for batch_start in range(0, len(users), BATCH_SIZE):
        batch_users = users[batch_start:batch_start + BATCH_SIZE]
        rows = []
        user_map = {}

        for u in batch_users:
            sc7 = db.query(func.count(models.Session.id)).filter(models.Session.user_id == u.id, models.Session.start_time >= seven_days_ago).scalar() or 0
            ec = db.query(func.count(models.Event.id)).filter(models.Event.user_id == u.id, models.Event.timestamp >= seven_days_ago).scalar() or 0
            ad = db.query(func.avg(models.Session.duration)).filter(models.Session.user_id == u.id, models.Session.start_time >= seven_days_ago).scalar() or 0.0
            last_ev = db.query(func.max(models.Event.timestamp)).filter(models.Event.user_id == u.id).scalar()
            dsl = (now - last_ev).days if last_ev else 999

            rows.append({'session_count_7d': sc7, 'event_count': ec, 'avg_duration': float(ad), 'days_since_last_activity': dsl})
            user_map[len(rows) - 1] = u.id

        if not rows:
            continue

        df = pd.DataFrame(rows)
        probs = np.array([_heuristic_churn(r) for r in rows])

        # Try ML model if features match
        if ml_model is not None:
            try:
                probs = ml_model.predict_proba(df)[:, 1]
            except Exception:
                pass

        # SHAP
        shap_vals = None
        if ml_model is not None and shap is not None:
            try:
                explainer = shap.TreeExplainer(ml_model)
                shap_vals = explainer.shap_values(df)
            except Exception:
                pass

        for idx, prob in enumerate(probs):
            uid = user_map[idx]
            top_reasons = []
            if shap_vals is not None:
                try:
                    sv = shap_vals[1] if isinstance(shap_vals, list) and len(shap_vals) > 1 else shap_vals
                    row_shap = sv[idx]
                    for i, _ in sorted(enumerate(np.abs(row_shap)), key=lambda x: x[1], reverse=True)[:3]:
                        top_reasons.append({"feature": df.columns[i], "impact": float(row_shap[i])})
                except Exception:
                    pass
            if not top_reasons:
                top_reasons = _heuristic_shap(rows[idx])

            status = db.query(models.RetentionStatus).filter(models.RetentionStatus.user_id == uid).first()
            if not status:
                status = models.RetentionStatus(user_id=uid)
                db.add(status)

            status.churn_probability = float(prob)
            status.shap_explanation = {"top_reasons": top_reasons}
            status.root_cause = generate_root_cause(float(prob), status.drift_score or 0.0, top_reasons)
            status.last_updated = datetime.utcnow()
            updated += 1

        db.commit()

    return {"status": "ok", "updated": updated}


def _heuristic_churn(row: dict) -> float:
    score = 0.5
    if row['days_since_last_activity'] > 14: score += 0.3
    elif row['days_since_last_activity'] > 7: score += 0.15
    if row['session_count_7d'] == 0: score += 0.2
    elif row['session_count_7d'] < 3: score += 0.1
    if row['event_count'] == 0: score += 0.1
    score -= min(0.3, row['session_count_7d'] * 0.03)
    return max(0.0, min(1.0, score))


def _heuristic_shap(row: dict) -> list:
    impacts = [
        {"feature": "days_since_last_activity", "impact": row['days_since_last_activity'] * 0.01},
        {"feature": "session_count_7d", "impact": -row['session_count_7d'] * 0.05},
        {"feature": "event_count", "impact": -row['event_count'] * 0.02},
        {"feature": "avg_duration", "impact": -row['avg_duration'] * 0.001},
    ]
    impacts.sort(key=lambda x: abs(x['impact']), reverse=True)
    return impacts[:3]


@app.get("/features")
def get_features(db: Session = Depends(get_db), current_user: models.AuthUser = Depends(auth.get_current_user)):
    features = db.query(models.FeatureUsage).filter(models.FeatureUsage.org_id == current_user.org_id).all()
    
    response = []
    for f in features:
        response.append({
            "feature_name": f.feature_name,
            "usage_count": f.usage_count,
            "adoption_rate": round(f.adoption_rate or 0.0, 3)
        })
    response.sort(key=lambda x: x["adoption_rate"], reverse=True)
    return response


@app.get("/analytics/cohort")
def get_cohort(db: Session = Depends(get_db), current_user: models.AuthUser = Depends(auth.get_current_user)):
    """Weekly cohort retention: % of week-0 users still active each week."""
    org_user_ids = [u.id for u in db.query(models.User.id).filter(models.User.org_id == current_user.org_id).all()]
    if not org_user_ids:
        return []

    all_metrics = db.query(models.EngagementMetric).filter(models.EngagementMetric.user_id.in_(org_user_ids)).all()
    weeks = sorted(set(m.week_start for m in all_metrics))
    if not weeks:
        return []

    baseline_users = {m.user_id for m in all_metrics if m.week_start == weeks[0] and m.session_count > 0}

    result = []
    for w in weeks:
        active_this_week = {m.user_id for m in all_metrics if m.week_start == w and m.session_count > 0}
        retained = len(baseline_users & active_this_week)
        result.append({
            "week": str(w),
            "retained_pct": round(retained / len(baseline_users) * 100, 1) if baseline_users else 0,
            "total_active": len(active_this_week),
        })
    return result


@app.get("/analytics/events/breakdown")
def get_event_breakdown(db: Session = Depends(get_db), current_user: models.AuthUser = Depends(auth.get_current_user)):
    """Event type distribution."""
    org_user_ids = [u.id for u in db.query(models.User.id).filter(models.User.org_id == current_user.org_id).all()]
    if not org_user_ids:
        return []

    rows = db.query(
        models.Event.event_type,
        func.count(models.Event.id).label("count")
    ).filter(models.Event.user_id.in_(org_user_ids)).group_by(models.Event.event_type).all()
    return [{"event_type": r.event_type, "count": r.count} for r in rows]

@app.get("/db/tables")
def get_tables(current_user: models.AuthUser = Depends(require_admin)):
    inspector = inspect(engine)
    return inspector.get_table_names()

@app.get("/db/sample")
def get_sample_data(table: str, db: Session = Depends(get_db), current_user: models.AuthUser = Depends(require_admin)):
    inspector = inspect(engine)
    allowed_tables = inspector.get_table_names()
    if table not in allowed_tables:
        raise HTTPException(status_code=400, detail="Invalid table name")
    
    query = text(f"SELECT * FROM {table} LIMIT 10")
    result = db.execute(query)
    
    columns = result.keys()
    return [dict(zip(columns, row)) for row in result]

class ChurnPredictionRequest(BaseModel):
    age: int
    gender: str
    tenure: int
    usage_frequency: int
    support_calls: int
    payment_delay: int
    subscription_type: str
    contract_length: str
    total_spend: float
    days_since_last_interaction: int

@app.post("/ml/predict_churn")
def predict_churn(req: ChurnPredictionRequest, current_user: models.AuthUser = Depends(auth.get_current_user)):
    if ml_model is None or ml_encoders is None:
        raise HTTPException(status_code=503, detail="ML model is not loaded")
        
    df = pd.DataFrame([{
        "Age": req.age,
        "Gender": req.gender,
        "Tenure": req.tenure,
        "Usage Frequency": req.usage_frequency,
        "Support Calls": req.support_calls,
        "Payment Delay": req.payment_delay,
        "Subscription Type": req.subscription_type,
        "Contract Length": req.contract_length,
        "Total Spend": req.total_spend,
        "Days Since Last Interaction": req.days_since_last_interaction
    }])
    
    for col in df.columns:
        if col in ml_encoders:
            df[col] = ml_encoders[col].transform(df[col])
            
    prob = float(ml_model.predict_proba(df)[0][1])
    is_churn = int(ml_model.predict(df)[0])
    
    return {
        "churn_probability": prob,
        "will_churn": bool(is_churn)
    }



class SimulatorRequest(BaseModel):
    event_type: str
    feature_name: Optional[str] = None

@app.post("/simulator/track")
def simulator_track(
    req: SimulatorRequest,
    db: Session = Depends(get_db),
    current_user: models.AuthUser = Depends(auth.get_current_user)
):
    org_id = current_user.org_id
    
    create_new = random.random() < 0.2
    users_in_org = db.query(models.User).filter(models.User.org_id == org_id).all()
    
    if create_new or not users_in_org:
        u = models.User(org_id=org_id, external_id=f"sim_{random.randint(1000,9999)}")
        db.add(u)
        db.commit()
        db.refresh(u)
    else:
        u = random.choice(users_in_org)
        
    s = models.Session(user_id=u.id, start_time=datetime.utcnow(), end_time=datetime.utcnow() + timedelta(minutes=5), duration=300)
    db.add(s)
    db.commit()
    db.refresh(s)
    
    ev = models.Event(
        user_id=u.id,
        session_id=s.id,
        event_type=req.event_type,
        feature_name=req.feature_name,
        timestamp=datetime.utcnow()
    )
    db.add(ev)
    db.commit()
    
    compute_engagement_metrics(db, org_id=org_id)
    compute_feature_usage(db, org_id=org_id)
    compute_retention_status(db, org_id=org_id)
    
    return {"status": "success", "event_type": req.event_type, "user_id": u.id}

@app.post("/ingest/csv")
async def ingest_csv(
    file: UploadFile = File(...),
    mode: str = Form(...),
    db: Session = Depends(get_db),
    current_user: models.AuthUser = Depends(auth.get_current_user)
):
    if mode not in ["replace", "append"]:
        raise HTTPException(status_code=400, detail="Invalid mode. Must be 'replace' or 'append'.")

    org_id = current_user.org_id

    if mode == "replace":
        user_ids = [u.id for u in db.query(models.User.id).filter(models.User.org_id == org_id).all()]
        if user_ids:
            db.query(models.FeatureUsage).filter(models.FeatureUsage.org_id == org_id).delete(synchronize_session=False)
            db.query(models.RetentionStatus).filter(models.RetentionStatus.user_id.in_(user_ids)).delete(synchronize_session=False)
            db.query(models.EngagementMetric).filter(models.EngagementMetric.user_id.in_(user_ids)).delete(synchronize_session=False)
            db.query(models.Event).filter(models.Event.user_id.in_(user_ids)).delete(synchronize_session=False)
            db.query(models.Session).filter(models.Session.user_id.in_(user_ids)).delete(synchronize_session=False)
            db.query(models.User).filter(models.User.org_id == org_id).delete(synchronize_session=False)
            db.commit()

    content = await file.read()
    try:
        text_content = content.decode('utf-8')
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid file encoding. Must be UTF-8 CSV.")
        
    reader = csv.DictReader(io.StringIO(text_content))
    required_cols = {"user_id", "session_id", "event_type", "feature_name", "timestamp"}
    if not reader.fieldnames or not required_cols.issubset(set(reader.fieldnames)):
        raise HTTPException(status_code=400, detail=f"Missing required columns. Expected at least: {required_cols}. Found: {reader.fieldnames}")

    existing_users = {u.external_id: u.id for u in db.query(models.User).filter(models.User.org_id == org_id, models.User.external_id != None).all()}
    
    existing_sessions = {}
    if mode == "append":
        user_ids_in_org = list(existing_users.values())
        if user_ids_in_org:
            existing_sessions = {s.external_id: s.id for s in db.query(models.Session).filter(models.Session.user_id.in_(user_ids_in_org), models.Session.external_id != None).all()}

    new_users = {}
    new_sessions = {}
    events_to_add = []
    
    for row in reader:
        ext_u_id = row.get('user_id')
        ext_s_id = row.get('session_id')
        ts_str = row.get('timestamp')
        dur_str = row.get('duration')
        
        if not ext_u_id:
            continue
            
        try:
            # handle timezone unaware dates returned by pandas by replacing NaT
            ts = pd.to_datetime(ts_str).to_pydatetime() if ts_str else datetime.utcnow()
            if pd.isna(ts): ts = datetime.utcnow()
        except:
            ts = datetime.utcnow()
            
        try:
            dur = float(dur_str) if dur_str else 0.0
        except:
            dur = 0.0
            
        if ext_u_id in existing_users:
            db_u_id = existing_users[ext_u_id]
        elif ext_u_id in new_users:
            db_u_id = new_users[ext_u_id].id
        else:
            u = models.User(org_id=org_id, external_id=ext_u_id, created_at=ts)
            db.add(u)
            db.flush()
            new_users[ext_u_id] = u
            db_u_id = u.id

        db_s_id = None
        if ext_s_id:
            if ext_s_id in existing_sessions:
                db_s_id = existing_sessions[ext_s_id]
            elif ext_s_id in new_sessions:
                db_s_id = new_sessions[ext_s_id].id
                ns = new_sessions[ext_s_id]
                # Avoid tzinfo comparison issues by checking if they match in tzinfo or converting to naive
                try:
                    if ts.replace(tzinfo=None) < ns.start_time.replace(tzinfo=None): ns.start_time = ts
                    if ts.replace(tzinfo=None) > ns.end_time.replace(tzinfo=None): ns.end_time = ts
                except:
                    pass
            else:
                s = models.Session(user_id=db_u_id, external_id=ext_s_id, start_time=ts, end_time=ts, duration=dur)
                db.add(s)
                db.flush()
                new_sessions[ext_s_id] = s
                db_s_id = s.id

        ev = models.Event(
            user_id=db_u_id,
            session_id=db_s_id,
            event_type=row.get('event_type'),
            feature_name=row.get('feature_name') if row.get('feature_name') else None,
            timestamp=ts
        )
        events_to_add.append(ev)

    if events_to_add:
        db.bulk_save_objects(events_to_add)
        db.commit()

    # Recompute Analytics
    compute_engagement_metrics(db, org_id=org_id)
    compute_feature_usage(db, org_id=org_id)
    compute_retention_status(db, org_id=org_id)
    
    # Re-run ML Predictions
    try:
        run_batch_predictions(db=db, current_user=current_user)
    except HTTPException as e:
        print(f"Warning: ML batch predictions skipped during ingestion: {e.detail}")
    except Exception as e:
        print(f"Warning: ML batch predictions skipped during ingestion: {e}")

    return {"status": "success", "records_ingested": len(events_to_add), "users_created": len(new_users)}


# ── Bulk Data Simulation ─────────────────────────────────────────────────────
class SimulateRequest(BaseModel):
    num_users: int = 500
    mode: str = "replace"

@app.post("/simulate/generate")
def simulate_generate(req: SimulateRequest, db: Session = Depends(get_db), current_user: models.AuthUser = Depends(auth.get_current_user)):
    try:
        return _do_simulate(req, db, current_user)
    except HTTPException:
        raise
    except Exception as e:
        print(f"Simulation error: {e}")
        import traceback; traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Simulation failed: {str(e)}")

def _do_simulate(req: SimulateRequest, db: Session, current_user: models.AuthUser):
    if req.num_users < 1 or req.num_users > 5000:
        raise HTTPException(status_code=400, detail="num_users must be between 1 and 5000")
    if req.mode not in ("replace", "append"):
        raise HTTPException(status_code=400, detail="mode must be 'replace' or 'append'")

    org_id = current_user.org_id
    now = datetime.utcnow()
    NUM_WEEKS = 6
    WEEK0 = (now - timedelta(weeks=NUM_WEEKS - 1)).date()
    EVENT_TYPES = ["login", "feature_use", "button_click", "page_view", "search", "logout"]
    FEATURES = ["search", "order", "payment", "profile", "recommendation", "analytics", "export", "notifications", "settings", "chat"]
    PROFILES = {
        "active":    {"prob": 0.30, "sessions": (6, 14), "drift": 0.0},
        "declining": {"prob": 0.25, "sessions": (3, 7),  "drift": -0.15},
        "at_risk":   {"prob": 0.25, "sessions": (1, 3),  "drift": -0.40},
        "churned":   {"prob": 0.20, "sessions": (0, 1),  "drift": -0.60},
    }

    if req.mode == "replace":
        user_ids = [u.id for u in db.query(models.User.id).filter(models.User.org_id == org_id).all()]
        if user_ids:
            db.query(models.FeatureUsage).filter(models.FeatureUsage.org_id == org_id).delete(synchronize_session=False)
            db.query(models.RetentionStatus).filter(models.RetentionStatus.user_id.in_(user_ids)).delete(synchronize_session=False)
            db.query(models.EngagementMetric).filter(models.EngagementMetric.user_id.in_(user_ids)).delete(synchronize_session=False)
            db.query(models.Event).filter(models.Event.user_id.in_(user_ids)).delete(synchronize_session=False)
            db.query(models.Session).filter(models.Session.user_id.in_(user_ids)).delete(synchronize_session=False)
            db.query(models.User).filter(models.User.org_id == org_id).delete(synchronize_session=False)
            db.commit()
            
    # Fix PostgreSQL sequence desync (caused by previous manual ID inserts in add_more_users.py)
    try:
        db.execute(text("SELECT setval('users_id_seq', COALESCE((SELECT MAX(id)+1 FROM users), 1), false)"))
        db.commit()
    except Exception:
        db.rollback()

    def pick_profile():
        r = random.random()
        cum = 0
        for name, cfg in PROFILES.items():
            cum += cfg["prob"]
            if r < cum:
                return name, cfg
        return "active", PROFILES["active"]

    created_users = 0
    total_sessions = 0
    total_events = 0

    for _ in range(req.num_users):
        profile_name, cfg = pick_profile()
        u = models.User(org_id=org_id, external_id=f"sim_{random.randint(10000,99999)}", created_at=now - timedelta(weeks=NUM_WEEKS + 1))
        db.add(u)
        db.flush()
        created_users += 1

        for week_idx in range(NUM_WEEKS):
            wstart = WEEK0 + timedelta(weeks=week_idx)
            wstart = wstart - timedelta(days=wstart.weekday())

            trend_factor = max(0.05, 1.0 + cfg["drift"] * week_idx)
            lo, hi = cfg["sessions"]
            num_sess = max(0, int(random.randint(lo, hi) * trend_factor + random.gauss(0, 0.5)))

            # Churned users: no activity in last 2 weeks
            if profile_name == "churned" and week_idx >= NUM_WEEKS - 2:
                num_sess = 0
            # At-risk: sharp drop last week
            if profile_name == "at_risk" and week_idx == NUM_WEEKS - 1:
                num_sess = max(0, num_sess // 3)

            for _ in range(num_sess):
                day_off = random.randint(0, 6)
                hour = random.randint(7, 22)
                start_dt = datetime(wstart.year, wstart.month, wstart.day, hour, random.randint(0, 59)) + timedelta(days=day_off)
                dur_mins = random.randint(3, 75)
                end_dt = start_dt + timedelta(minutes=dur_mins)

                sess = models.Session(user_id=u.id, start_time=start_dt, end_time=end_dt, duration=dur_mins * 60.0)
                db.add(sess)
                db.flush()
                total_sessions += 1

                num_ev = random.randint(2, 12)
                for _ in range(num_ev):
                    ev_ts = start_dt + timedelta(seconds=random.randint(0, dur_mins * 60))
                    ev_type = random.choice(EVENT_TYPES)
                    feat = random.choice(FEATURES) if ev_type == "feature_use" else (random.choice(FEATURES) if random.random() > 0.7 else None)
                    db.add(models.Event(user_id=u.id, session_id=sess.id, event_type=ev_type, feature_name=feat, timestamp=ev_ts))
                    total_events += 1

        if created_users % 50 == 0:
            db.commit()

    db.commit()

    # Post-simulation pipeline
    compute_engagement_metrics(db, org_id=org_id)
    compute_feature_usage(db, org_id=org_id)
    compute_retention_status(db, org_id=org_id)

    try:
        run_batch_predictions(db=db, current_user=current_user)
    except Exception as e:
        print(f"Warning: ML batch skipped during simulation: {e}")

    return {
        "status": "success",
        "users_created": created_users,
        "sessions_created": total_sessions,
        "events_created": total_events,
    }

