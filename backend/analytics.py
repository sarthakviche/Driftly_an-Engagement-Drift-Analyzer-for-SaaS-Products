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

def compute_engagement_metrics(db: Session):
    """
    Computes engagement_metrics per user per week.
    engagement_score = 0.4 * session_count + 0.4 * event_count + 0.2 * avg_duration
    """
    # Simple strategy: clear and rebuild metrics on new ingestion
    db.query(models.EngagementMetric).delete()
    db.commit()

    # Dictionary to hold aggregated stats: Key = (user_id, week_start_date)
    stats = defaultdict(lambda: {'sessions': 0, 'events': 0, 'total_duration': 0.0})

    # 1. Aggregate Sessions
    for session in db.query(models.Session).all():
        if not session.start_time:
            continue
        week_start, _ = get_week_boundaries(session.start_time)
        key = (session.user_id, week_start)
        
        stats[key]['sessions'] += 1
        if session.duration is not None:
            stats[key]['total_duration'] += session.duration

    # 2. Aggregate Events
    for event in db.query(models.Event).all():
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


def compute_retention_status(db: Session):
    """
    Computes engagement drift per user.
    drift = (current - baseline) / baseline
    Stores drift_score and risk_level in retention_status table.
    """
    db.query(models.RetentionStatus).delete()
    db.commit()

    metrics = db.query(models.EngagementMetric).all()
    if not metrics:
        return

    # Find the most recent week globally to act as the "current week"
    current_week = max(m.week_start for m in metrics)

    # Organize metrics by user_id and week_start
    user_scores = defaultdict(dict)
    for m in metrics:
        user_scores[m.user_id][m.week_start] = m.engagement_score

    users = db.query(models.User.id).all()
    
    statuses = []
    for (u_id,) in users:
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


def compute_feature_usage(db: Session):
    """
    Computes feature usage per week.
    adoption_rate = unique_users / total_active_users (per week)
    """
    db.query(models.FeatureUsage).delete()
    db.commit()

    # Data structures to aggregate event data
    # weekly_stats[week_start][feature_name] = {'usage_count': X, 'users': set()}
    weekly_stats = defaultdict(lambda: defaultdict(lambda: {'usage_count': 0, 'users': set()}))
    # weekly_active_users[week_start] = set of all active user_ids in that week
    weekly_active_users = defaultdict(set)

    for event in db.query(models.Event).all():
        if not event.timestamp or not event.feature_name:
            continue
        
        week_start, week_end = get_week_boundaries(event.timestamp)
        feature = event.feature_name
        user_id = event.user_id

        # Update feature-specific stats
        weekly_stats[week_start][feature]['usage_count'] += 1
        weekly_stats[week_start][feature]['users'].add(user_id)
        
        # Update global active users for the week
        weekly_active_users[week_start].add(user_id)

    usages_to_insert = []
    for week_start, features in weekly_stats.items():
        week_end = week_start + timedelta(days=6)
        total_active_users = len(weekly_active_users[week_start])

        for feature_name, data in features.items():
            usage_count = data['usage_count']
            unique_users = len(data['users'])
            
            adoption_rate = (unique_users / total_active_users) if total_active_users > 0 else 0.0

            usage = models.FeatureUsage(
                feature_name=feature_name,
                week_start=week_start,
                week_end=week_end,
                usage_count=usage_count,
                unique_users=unique_users,
                adoption_rate=adoption_rate
            )
            usages_to_insert.append(usage)

    if usages_to_insert:
        db.bulk_save_objects(usages_to_insert)
        db.commit()
