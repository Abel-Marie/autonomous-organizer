"""
Database models for Autonomous Personal Organizer
"""

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Index

db = SQLAlchemy()


class Task(db.Model):
    """Task model for storing user tasks"""

    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    priority = db.Column(db.String(20), nullable=False, default='medium')  # high, medium, low
    category = db.Column(db.String(50), nullable=False, default='other')
    start_time = db.Column(db.DateTime, nullable=False)
    duration_minutes = db.Column(db.Integer, default=60)

    # Recurrence fields
    is_recurring = db.Column(db.Boolean, default=False)
    recurrence_frequency = db.Column(db.String(20))  # daily, weekly, monthly, yearly
    recurrence_interval = db.Column(db.Integer, default=1)
    recurrence_count = db.Column(db.Integer)
    recurrence_until = db.Column(db.DateTime)
    recurrence_days = db.Column(db.String(100))  # Comma-separated days (MO,TU,WE)

    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime)

    # Google Calendar integration
    calendar_event_id = db.Column(db.String(255))

    # Future: User association
    # user_id = db.Column(db.Integer, db.ForeignKey('users.id'))

    # Indexes for common queries
    __table_args__ = (
        Index('idx_start_time', 'start_time'),
        Index('idx_priority', 'priority'),
        Index('idx_category', 'category'),
        Index('idx_completed', 'completed'),
    )

    def to_dict(self):
        """Convert task to dictionary"""
        result = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'priority': self.priority,
            'category': self.category,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'duration_minutes': self.duration_minutes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'completed': self.completed,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
        }

        # Add recurrence info if applicable
        if self.is_recurring:
            result['recurrence'] = {
                'frequency': self.recurrence_frequency,
                'interval': self.recurrence_interval,
                'count': self.recurrence_count,
                'until': self.recurrence_until.isoformat() if self.recurrence_until else None,
                'days': self.recurrence_days.split(',') if self.recurrence_days else None
            }

        return result

    def __repr__(self):
        return f'<Task {self.id}: {self.title}>'


class APIUsage(db.Model):
    """Track API usage for monitoring and cost control"""

    __tablename__ = 'api_usage'

    id = db.Column(db.Integer, primary_key=True)
    endpoint = db.Column(db.String(100), nullable=False)
    service = db.Column(db.String(50))  # gemini, google_calendar
    tokens_used = db.Column(db.Integer)
    cost_estimate = db.Column(db.Float)
    response_time_ms = db.Column(db.Integer)
    success = db.Column(db.Boolean, default=True)
    error_message = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    # Future: User association
    # user_id = db.Column(db.Integer, db.ForeignKey('users.id'))

    __table_args__ = (
        Index('idx_timestamp', 'timestamp'),
        Index('idx_service', 'service'),
    )

    def __repr__(self):
        return f'<APIUsage {self.service} at {self.timestamp}>'


class DeletedTask(db.Model):
    """Store deleted tasks for undo functionality"""

    __tablename__ = 'deleted_tasks'

    id = db.Column(db.Integer, primary_key=True)
    task_data = db.Column(db.JSON, nullable=False)  # Store full task as JSON
    deleted_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    # Auto-cleanup after 7 days
    def is_expired(self, days=7):
        """Check if deleted task is older than specified days"""
        from datetime import timedelta
        return (datetime.utcnow() - self.deleted_at) > timedelta(days=days)

    def __repr__(self):
        return f'<DeletedTask {self.id} deleted at {self.deleted_at}>'
