import sys
sys.path.insert(0, 'd:/development/driftly')

# Test the dashboard function directly
from backend.database import SessionLocal
from backend import models
from sqlalchemy import func
from datetime import datetime, timedelta

db = SessionLocal()
try:
    # Test basic queries
    total_users = db.query(models.User).count()
    print(f"✓ Total users: {total_users}")
    
    active_count = db.query(models.RetentionStatus).filter_by(risk_level="ACTIVE").count()
    print(f"✓ Active users: {active_count}")
    
    # Test engagement metrics
    trend_data = db.query(
        models.EngagementMetric.week_start,
        func.avg(models.EngagementMetric.engagement_score).label("avg_score"),
    ).group_by(models.EngagementMetric.week_start).order_by(models.EngagementMetric.week_start).all()
    print(f"✓ Trend data rows: {len(trend_data)}")
    
    # Test sessions
    total_sessions = db.query(models.Session).count()
    print(f"✓ Total sessions: {total_sessions}")
    
    # Test feature usage (where the bug might be)
    current_f_week = db.query(func.max(models.FeatureUsage.week_start)).scalar()
    print(f"✓ Current feature week: {current_f_week}")
    
    if current_f_week:
        current_features = db.query(models.FeatureUsage).filter(models.FeatureUsage.week_start == current_f_week).all()
        print(f"✓ Current features: {len(current_features)}")
        
        low_adoption = False
        for f in current_features:
            if f.adoption_rate is not None and f.adoption_rate < 0.2:
                low_adoption = True
        print(f"✓ Low adoption: {low_adoption}")
    
    # Test /users/risk query
    results = db.query(
        models.User.id,
        models.RetentionStatus.drift_score,
        models.RetentionStatus.risk_level,
        models.RetentionStatus.churn_probability
    ).outerjoin(models.RetentionStatus, models.User.id == models.RetentionStatus.user_id).all()
    
    print(f"✓ Users/risk query returned: {len(results)} rows")
    for row in results[:3]:
        print(f"  - User {row.id}: churn={row.churn_probability}, risk={row.risk_level}")
    
    print("\n✓ All tests passed!")
    
except Exception as e:
    import traceback
    print(f"✗ Error: {e}")
    print(f"Type: {type(e)}")
    traceback.print_exc()
finally:
    db.close()
