from collections import defaultdict
from datetime import timedelta
from sqlalchemy.orm import Session
import models

def get_week_boundaries(date_obj):
    """Returns the start (Monday) and end (Sunday) dates of the week."""
    # Python's weekday(): Monday is 0, Sunday is 6
    week_start = (date_obj - timedelta(days=date_obj.weekday())).date()
    week_end = week_start + timedelta(days=6)
    return week_start, week_end

def compute_engagement_metrics(db: Session, org_id: int = None):
    """
    Computes engagement_metrics per user per week.
    engagement_score = 0.4 * session_count + 0.4 * event_count + 0.2 * avg_duration
    """
    if org_id:
        user_ids = [u.id for u in db.query(models.User.id).filter(models.User.org_id == org_id).all()]
        db.query(models.EngagementMetric).filter(models.EngagementMetric.user_id.in_(user_ids)).delete(synchronize_session=False)
    else:
        user_ids = [u.id for u in db.query(models.User.id).all()]
        db.query(models.EngagementMetric).delete()
    db.commit()

    if not user_ids:
        return

    stats = defaultdict(lambda: {'sessions': 0, 'events': 0, 'total_duration': 0.0})

    # 1. Aggregate Sessions
    for session in db.query(models.Session).filter(models.Session.user_id.in_(user_ids)).all():
        if not session.start_time:
            continue
        week_start, _ = get_week_boundaries(session.start_time)
        key = (session.user_id, week_start)
        
        stats[key]['sessions'] += 1
        if session.duration is not None:
            stats[key]['total_duration'] += session.duration

    # 2. Aggregate Events
    for event in db.query(models.Event).filter(models.Event.user_id.in_(user_ids)).all():
        if not event.timestamp:
            continue
        week_start, _ = get_week_boundaries(event.timestamp)
        key = (event.user_id, week_start)
        
        stats[key]['events'] += 1

    # 3. Calculate and store metrics
    metrics_to_insert = []
    for (user_id, week_start), data in stats.items():
        session_count = data['sessions']
        event_count = data['events']
        total_duration = data['total_duration']
        
        avg_duration = (total_duration / session_count) if session_count > 0 else 0.0
        
        # Apply the specified formula
        engagement_score = (0.4 * session_count) + (0.4 * event_count) + (0.2 * avg_duration)
        
        week_end = week_start + timedelta(days=6)
        
        metric = models.EngagementMetric(
            user_id=user_id,
            week_start=week_start,
            week_end=week_end,
            session_count=session_count,
            event_count=event_count,
            avg_duration=avg_duration,
            engagement_score=engagement_score
        )
        metrics_to_insert.append(metric)

    if metrics_to_insert:
        db.bulk_save_objects(metrics_to_insert)
        db.commit()


def compute_retention_status(db: Session, org_id: int = None):
    """
    Computes engagement drift per user.
    drift = (current - baseline) / baseline
    Stores drift_score and risk_level in retention_status table.
    """
    if org_id:
        user_ids = [u.id for u in db.query(models.User.id).filter(models.User.org_id == org_id).all()]
        db.query(models.RetentionStatus).filter(models.RetentionStatus.user_id.in_(user_ids)).delete(synchronize_session=False)
        metrics = db.query(models.EngagementMetric).filter(models.EngagementMetric.user_id.in_(user_ids)).all()
    else:
        db.query(models.RetentionStatus).delete()
        metrics = db.query(models.EngagementMetric).all()
        user_ids = [u.id for u in db.query(models.User.id).all()]
    db.commit()

    if not metrics:
        return

    # Find the most recent week globally to act as the "current week"
    current_week = max(m.week_start for m in metrics)

    # Organize metrics by user_id and week_start
    user_scores = defaultdict(dict)
    for m in metrics:
        user_scores[m.user_id][m.week_start] = m.engagement_score
    
    statuses = []
    for u_id in user_ids:
        scores = user_scores.get(u_id, {})
        current_score = scores.get(current_week, 0.0)

        # Baseline: Average of the previous 4 weeks
        baseline_scores = []
        for i in range(1, 5):
            past_week = current_week - timedelta(days=i * 7)
            baseline_scores.append(scores.get(past_week, 0.0))

        baseline = sum(baseline_scores) / 4.0

        if baseline == 0:
            drift = 0.0
        else:
            drift = (current_score - baseline) / baseline

        # Risk Classification
        if drift >= -0.30:
            risk_level = "ACTIVE"
        elif drift > -0.60:
            risk_level = "DECLINING"
        else:
            risk_level = "AT_RISK"

        status = models.RetentionStatus(
            user_id=u_id,
            drift_score=drift,
            risk_level=risk_level
        )
        statuses.append(status)

    if statuses:
        db.bulk_save_objects(statuses)
        db.commit()


def compute_feature_usage(db: Session, org_id: int = None):
    """
    Computes overall feature usage per org_id.
    adoption_rate = unique_users / total_users_in_org
    """
    if org_id:
        db.query(models.FeatureUsage).filter(models.FeatureUsage.org_id == org_id).delete(synchronize_session=False)
    else:
        db.query(models.FeatureUsage).delete()
    db.commit()

    # Get total users per org
    org_user_counts = defaultdict(int)
    query_users = db.query(models.User)
    if org_id:
        query_users = query_users.filter(models.User.org_id == org_id)
        
    for u in query_users.all():
        if u.org_id:
            org_user_counts[u.org_id] += 1

    # aggregate event data: org_stats[org_id][feature_name] = {'usage_count': X, 'users': set()}
    org_stats = defaultdict(lambda: defaultdict(lambda: {'usage_count': 0, 'users': set()}))

    for event, user in db.query(models.Event, models.User).join(models.User, models.Event.user_id == models.User.id).filter(models.Event.event_type == "feature_use").all():
        if not event.feature_name or not user.org_id:
            continue
        
        feature = event.feature_name
        org_id = user.org_id
        user_id = event.user_id

        org_stats[org_id][feature]['usage_count'] += 1
        org_stats[org_id][feature]['users'].add(user_id)

    usages_to_insert = []
    for org_id, features in org_stats.items():
        total_users = org_user_counts[org_id]

        for feature_name, data in features.items():
            usage_count = data['usage_count']
            unique_users = len(data['users'])
            
            adoption_rate = (unique_users / total_users) if total_users > 0 else 0.0

            usage = models.FeatureUsage(
                org_id=org_id,
                feature_name=feature_name,
                usage_count=usage_count,
                unique_users=unique_users,
                adoption_rate=adoption_rate
            )
            usages_to_insert.append(usage)

    if usages_to_insert:
        db.bulk_save_objects(usages_to_insert)
        db.commit()
