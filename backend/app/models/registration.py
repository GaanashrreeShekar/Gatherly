from datetime import datetime, timezone
from app import db


class Registration(db.Model):
    __tablename__ = "registrations"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    event_id = db.Column(db.Integer, db.ForeignKey("events.id", ondelete="CASCADE"), nullable=False, index=True)
    registration_date = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    status = db.Column(db.String(12), nullable=False, default="ACTIVE")
    __table_args__ = (db.UniqueConstraint("user_id", "event_id", name="uq_registration_user_event"),)
    user = db.relationship("User", back_populates="registrations")
    event = db.relationship("Event", back_populates="registrations")

    def to_dict(self):
        return {"id": self.id, "user_id": self.user_id, "event_id": self.event_id, "registration_date": self.registration_date.isoformat(), "status": self.status, "event": self.event.to_dict()}
