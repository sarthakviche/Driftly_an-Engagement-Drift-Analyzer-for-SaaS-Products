from sqlalchemy import Column, Integer, String, Float, DateTime, Date, ForeignKey, Index, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class Organization(Base):
    __tablename__ = 'organizations'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    auth_users = relationship("AuthUser", back_populates="organization")
    users = relationship("User", back_populates="organization")

class AuthUser(Base):
    __tablename__ = 'auth_users'
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    org_id = Column(Integer, ForeignKey('organizations.id'), nullable=True)
    role = Column(String, default="user")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    organization = relationship("Organization", back_populates="auth_users")

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String, index=True, nullable=True)
    org_id = Column(Integer, ForeignKey('organizations.id'), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    organization = relationship("Organization", back_populates="users")
    
    sessions = relationship("Session", back_populates="user")
    events = relationship("Event", back_populates="user")
    engagement_metrics = relationship("EngagementMetric", back_populates="user")
    retention_status = relationship("RetentionStatus", back_populates="user", uselist=False)

class Session(Base):
    __tablename__ = 'sessions'
    
    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String, index=True, nullable=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    start_time = Column(DateTime)
    end_time = Column(DateTime)
    duration = Column(Float)
    
    user = relationship("User", back_populates="sessions")
    events = relationship("Event", back_populates="session")

class Event(Base):
    __tablename__ = 'events'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    session_id = Column(Integer, ForeignKey('sessions.id'))
    event_type = Column(String)
    feature_name = Column(String)
    timestamp = Column(DateTime, index=True)
    
    user = relationship("User", back_populates="events")
    session = relationship("Session", back_populates="events")

class EngagementMetric(Base):
    __tablename__ = 'engagement_metrics'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    week_start = Column(Date)
    week_end = Column(Date)
    session_count = Column(Integer)
    event_count = Column(Integer)
    avg_duration = Column(Float)
    engagement_score = Column(Float)
    
    user = relationship("User", back_populates="engagement_metrics")

class RetentionStatus(Base):
    __tablename__ = 'retention_status'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    drift_score = Column(Float)
    churn_probability = Column(Float, nullable=True)
    shap_explanation = Column(JSON, nullable=True)
    root_cause = Column(String, nullable=True)
    risk_level = Column(String)
    last_updated = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="retention_status")

class FeatureUsage(Base):
    __tablename__ = 'feature_usage'
    
    id = Column(Integer, primary_key=True, index=True)
    org_id = Column(Integer, ForeignKey('organizations.id'), nullable=True)
    feature_name = Column(String)
    usage_count = Column(Integer)
    unique_users = Column(Integer)
    adoption_rate = Column(Float)
class ActionLog(Base):
    __tablename__ = 'actions_log'
    
    id = Column(Integer, primary_key=True, index=True)
    org_id = Column(Integer, ForeignKey('organizations.id'), nullable=True)
    action_type = Column(String)
    target_segment = Column(String)
    user_count = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
