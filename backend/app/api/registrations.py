from datetime import date
from flask import Blueprint
from flask_jwt_extended import get_jwt_identity, jwt_required
from sqlalchemy.exc import IntegrityError
from app import db
from app.models import Event, Registration

registrations_bp = Blueprint("registrations", __name__)


@registrations_bp.post("/events/<int:event_id>")
@jwt_required()
def register(event_id):
    user_id = int(get_jwt_identity())
    event = db.session.get(Event, event_id)
    if not event: return {"error": "Event not found"}, 404
    if event.event_date < date.today(): return {"error": "Event has already passed"}, 409
    existing = Registration.query.filter_by(user_id=user_id, event_id=event_id).first()
    if existing and existing.status == "ACTIVE": return {"error": "Already registered for this event"}, 409
    active_count = Registration.query.filter_by(event_id=event_id, status="ACTIVE").count()
    if active_count >= event.capacity: return {"error": "Event is full"}, 409
    if existing:
        existing.status = "ACTIVE"
        from datetime import datetime, timezone
        existing.registration_date = datetime.now(timezone.utc)
        registration = existing
    else:
        registration = Registration(user_id=user_id, event_id=event_id)
        db.session.add(registration)
    try: db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return {"error": "Already registered for this event"}, 409
    return {"registration": registration.to_dict()}, 201


@registrations_bp.get("")
@jwt_required()
def my_registrations():
    user_id = int(get_jwt_identity())
    rows = Registration.query.filter_by(user_id=user_id).order_by(Registration.registration_date.desc()).all()
    return {"registrations": [r.to_dict() for r in rows]}, 200


@registrations_bp.delete("/<int:registration_id>")
@jwt_required()
def cancel(registration_id):
    user_id = int(get_jwt_identity())
    registration = db.session.get(Registration, registration_id)
    if not registration: return {"error": "Registration not found"}, 404
    if registration.user_id != user_id: return {"error": "You cannot access this registration"}, 403
    if registration.status == "CANCELLED": return {"error": "Registration is already cancelled"}, 409
    registration.status = "CANCELLED"
    db.session.commit()
    return {"registration": registration.to_dict()}, 200
