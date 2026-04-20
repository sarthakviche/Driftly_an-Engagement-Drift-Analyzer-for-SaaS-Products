import csv
import io
from datetime import datetime, timedelta
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from collections import defaultdict
from database import engine, Base, get_db
import models
from analytics import compute_engagement_metrics, compute_retention_status, compute_feature_usage

app = FastAPI(title="Driftly API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database tables on startup
Base.metadata.create_all(bind=engine)


@app.get("/dashboard")
def get_dashboard(db: Session = Depends(get_db)):
    total_users = db.query(models.User).count()

    active_count   = db.query(models.RetentionStatus).filter_by(risk_level="ACTIVE").count()
    declining_count= db.query(models.RetentionStatus).filter_by(risk_level="DECLINING").count()
    at_risk_count  = db.query(models.RetentionStatus).filter_by(risk_level="AT_RISK").count()

    # Engagement trend (average score per week)
    trend_data = db.query(
        models.EngagementMetric.week_start,
        func.avg(models.EngagementMetric.engagement_score).label("avg_score"),
        func.avg(models.EngagementMetric.session_count).label("avg_sessions"),
        func.avg(models.EngagementMetric.event_count).label("avg_events"),
    ).group_by(models.EngagementMetric.week_start).order_by(models.EngagementMetric.week_start).all()

    trend = [{
        "week": str(row.week_start),
        "average_score": round(row.avg_score or 0, 2),
        "avg_sessions":  round(row.avg_sessions or 0, 2),
        "avg_events":    round(row.avg_events or 0, 2),
    } for row in trend_data]

    # Session stats
    total_sessions = db.query(models.Session).count()
    total_events   = db.query(models.Event).count()

    avg_duration_row = db.query(func.avg(models.Session.duration)).scalar() or 0
    avg_duration_mins = round(avg_duration_row / 60, 1)

    # Weekly active users (users with at least one session in current week)
    current_week = db.query(func.max(models.EngagementMetric.week_start)).scalar()
    wau = db.query(models.EngagementMetric).filter(
        models.EngagementMetric.week_start == current_week,
        models.EngagementMetric.session_count > 0
    ).count()

    # Risk score distribution for histogram buckets
    risk_scores = db.query(models.RetentionStatus.drift_score).all()
    score_values = [round((r.drift_score or 0) * 100, 1) for r in risk_scores]
    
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
    }


@app.get("/users/risk")
def get_users_risk(db: Session = Depends(get_db)):
    results = db.query(
        models.User.id,
        models.RetentionStatus.drift_score,
        models.RetentionStatus.risk_level
    ).join(models.RetentionStatus, models.User.id == models.RetentionStatus.user_id).all()

    current_week = db.query(func.max(models.EngagementMetric.week_start)).scalar()

    current_metrics = {
        m.user_id: m
        for m in db.query(models.EngagementMetric).filter(
            models.EngagementMetric.week_start == current_week
        ).all()
    } if current_week else {}

    last_active_subq = db.query(
        models.Event.user_id,
        func.max(models.Event.timestamp).label("last_active")
    ).group_by(models.Event.user_id).all()

    last_active_map = {row.user_id: row.last_active for row in last_active_subq}

    response = []
    for row in results:
        m = current_metrics.get(row.id)
        response.append({
            "user_id":          row.id,
            "engagement_score": round(m.engagement_score, 2) if m else 0.0,
            "session_count":    m.session_count if m else 0,
            "event_count":      m.event_count if m else 0,
            "avg_duration_mins": round((m.avg_duration or 0) / 60, 1) if m else 0,
            "drift_score":      round(row.drift_score or 0, 3),
            "risk_level":       row.risk_level,
            "last_active":      str(last_active_map.get(row.id)) if last_active_map.get(row.id) else None,
        })

    return response


@app.get("/users/{user_id}")
def get_user_detail(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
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
        "engagement_trend": engagement_trend,
        "recent_events":   event_activity,
    }


@app.get("/features")
def get_features(db: Session = Depends(get_db)):
    features_db = db.query(models.FeatureUsage).order_by(models.FeatureUsage.week_start).all()

    features_map = defaultdict(list)
    for f in features_db:
        features_map[f.feature_name].append({
            "week":         str(f.week_start),
            "usage_count":  f.usage_count,
            "unique_users": f.unique_users,
            "adoption_rate": round(f.adoption_rate or 0, 3),
        })

    current_week = db.query(func.max(models.FeatureUsage.week_start)).scalar()

    response = []
    for feature_name, trends in features_map.items():
        latest = next((t for t in trends if t["week"] == str(current_week)), None)
        response.append({
            "feature_name":         feature_name,
            "current_adoption_rate": latest["adoption_rate"] if latest else 0.0,
            "current_usage_count":  latest["usage_count"]  if latest else 0,
            "current_unique_users": latest["unique_users"] if latest else 0,
            "trends": trends,
        })

    response.sort(key=lambda x: x["current_adoption_rate"], reverse=True)
    return response


@app.get("/analytics/cohort")
def get_cohort(db: Session = Depends(get_db)):
    """Weekly cohort retention: % of week-0 users still active each week."""
    all_metrics = db.query(models.EngagementMetric).all()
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
def get_event_breakdown(db: Session = Depends(get_db)):
    """Event type distribution."""
    rows = db.query(
        models.Event.event_type,
        func.count(models.Event.id).label("count")
    ).group_by(models.Event.event_type).all()
    return [{"event_type": r.event_type, "count": r.count} for r in rows]
