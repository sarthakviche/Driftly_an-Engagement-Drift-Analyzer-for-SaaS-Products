from sqlalchemy import Column, Integer, String, Float, DateTime, Date, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    sessions = relationship("Session", back_populates="user")
    events = relationship("Event", back_populates="user")
    engagement_metrics = relationship("EngagementMetric", back_populates="user")
    retention_status = relationship("RetentionStatus", back_populates="user", uselist=False)

class Session(Base):
    __tablename__ = 'sessions'
    
    id = Column(Integer, primary_key=True, index=True)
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
    risk_level = Column(String)
    last_updated = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="retention_status")

class FeatureUsage(Base):
    __tablename__ = 'feature_usage'
    
    id = Column(Integer, primary_key=True, index=True)
    feature_name = Column(String)
    week_start = Column(Date)
    week_end = Column(Date)
    usage_count = Column(Integer)
    unique_users = Column(Integer)
    adoption_rate = Column(Float)
