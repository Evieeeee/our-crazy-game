"""
Database models and utilities for the agentic workflow
"""
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import config

Base = declarative_base()


class CalendarEntry(Base):
    """Model for storing calendar entries"""
    __tablename__ = 'calendar_entries'

    id = Column(Integer, primary_key=True)
    calendar_event_id = Column(String(255), unique=True, nullable=False)
    title = Column(String(500))
    description = Column(Text)
    attendee_email = Column(String(255))
    attendee_name = Column(String(255))
    event_datetime = Column(DateTime)
    location = Column(String(500))
    detected_at = Column(DateTime, default=datetime.utcnow)
    processed = Column(Boolean, default=False)


class Contact(Base):
    """Model for storing contact information"""
    __tablename__ = 'contacts'

    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False)
    name = Column(String(255))
    company = Column(String(255))
    website = Column(String(500))
    linkedin_url = Column(String(500))
    twitter_handle = Column(String(100))
    facebook_url = Column(String(500))
    instagram_handle = Column(String(100))
    other_social = Column(JSON)
    last_updated = Column(DateTime, default=datetime.utcnow)


class MonitoredEvent(Base):
    """Model for storing events detected on contacts' platforms"""
    __tablename__ = 'monitored_events'

    id = Column(Integer, primary_key=True)
    contact_id = Column(Integer, nullable=False)
    event_type = Column(String(50))  # 'blog_post', 'product', 'social_post', 'reel', etc.
    platform = Column(String(50))  # 'website', 'twitter', 'linkedin', etc.
    title = Column(String(500))
    content = Column(Text)
    url = Column(String(1000))
    detected_at = Column(DateTime, default=datetime.utcnow)
    processed = Column(Boolean, default=False)


class OutreachMessage(Base):
    """Model for storing outreach messages sent"""
    __tablename__ = 'outreach_messages'

    id = Column(Integer, primary_key=True)
    contact_id = Column(Integer, nullable=False)
    event_id = Column(Integer)
    message_type = Column(String(50))  # 'email', 'twitter', 'linkedin', etc.
    message_content = Column(Text)
    recipient = Column(String(255))
    sent_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(50))  # 'sent', 'failed', 'pending'
    response_received = Column(Boolean, default=False)


class WorkflowLog(Base):
    """Model for logging workflow activities"""
    __tablename__ = 'workflow_logs'

    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    level = Column(String(20))  # 'INFO', 'ERROR', 'WARNING', 'DEBUG'
    module = Column(String(100))
    message = Column(Text)
    details = Column(JSON)


# Database initialization
engine = create_engine(f'sqlite:///{config.DATABASE_PATH}')
Base.metadata.create_all(engine)
SessionLocal = sessionmaker(bind=engine)


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        return db
    finally:
        pass


def log_workflow(level, module, message, details=None):
    """Log workflow activity to database"""
    db = SessionLocal()
    try:
        log = WorkflowLog(
            level=level,
            module=module,
            message=message,
            details=details or {}
        )
        db.add(log)
        db.commit()
    except Exception as e:
        print(f"Error logging to database: {e}")
    finally:
        db.close()
