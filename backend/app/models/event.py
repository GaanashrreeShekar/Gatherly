from datetime import datetime, timezone
from app import db


class Event(db.Model):
    __tablename__ = "events"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(100), nullable=False, index=True)
    venue = db.Column(db.String(255), nullable=False)
    event_date = db.Column(db.Date, nullable=False, index=True)
    event_time = db.Column(db.Time, nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    image_url = db.Column(db.String(2048))
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    registrations = db.relationship("Registration", back_populates="event", cascade="all, delete-orphan")

    def to_dict(self, include_participant_count=False):
        result = {"id": self.id, "title": self.title, "description": self.description, "category": self.category, "venue": self.venue, "event_date": self.event_date.isoformat(), "event_time": self.event_time.isoformat(), "capacity": self.capacity, "image_url": self.image_url, "created_at": self.created_at.isoformat()}
        if include_participant_count:
            result["participant_count"] = sum(r.status == "ACTIVE" for r in self.registrations)
        return result
