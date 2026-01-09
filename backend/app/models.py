import uuid
from datetime import datetime
from app import db


class Subscription(db.Model):
    """Model for user digest subscriptions."""

    __tablename__ = 'subscriptions'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = db.Column(db.String(255), nullable=False)
    prompt = db.Column(db.Text, nullable=False)
    send_time = db.Column(db.Time, nullable=False)
    timezone = db.Column(db.String(50), nullable=False)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship to executions
    executions = db.relationship('Execution', backref='subscription', lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'prompt': self.prompt,
            'send_time': self.send_time.strftime('%H:%M'),
            'timezone': self.timezone,
            'active': self.active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }


class Execution(db.Model):
    """Model for tracking daily execution of subscriptions."""

    __tablename__ = 'executions'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    subscription_id = db.Column(db.String(36), db.ForeignKey('subscriptions.id', ondelete='CASCADE'), nullable=False)
    scheduled_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='pending')
    result = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('subscription_id', 'scheduled_date', name='unique_subscription_date'),
        db.Index('idx_executions_status', 'status'),
        db.Index('idx_executions_scheduled_date', 'scheduled_date'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'subscription_id': self.subscription_id,
            'scheduled_date': self.scheduled_date.isoformat() if self.scheduled_date else None,
            'status': self.status,
            'result': self.result,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
