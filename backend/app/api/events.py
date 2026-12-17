from datetime import date
from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app import db
from app.models import Event, Registration
from app.services.auth import roles_required
from app.services.validation import event_values

events_bp = Blueprint("events", __name__)


@events_bp.get("")
def list_events():
    query = Event.query.filter(Event.event_date >= date.today())
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()
    if search:
        term = f"%{search[:100]}%"
        query = query.filter(db.or_(Event.title.ilike(term), Event.description.ilike(term), Event.venue.ilike(term)))
    if category: query = query.filter(Event.category.ilike(category[:100]))
    return {"events": [e.to_dict() for e in query.order_by(Event.event_date, Event.event_time).all()]}, 200


@events_bp.get("/<int:event_id>")
def get_event(event_id):
    event = db.session.get(Event, event_id)
    if not event: return {"error": "Event not found"}, 404
    return {"event": event.to_dict()}, 200


@events_bp.post("")
@roles_required("ADMIN")
def create_event():
    values, errors = event_values(request.get_json(silent=True))
    if errors: return {"error": "Validation failed", "details": errors}, 400
    event = Event(**values)
    db.session.add(event); db.session.commit()
    return {"event": event.to_dict()}, 201


@events_bp.patch("/<int:event_id>")
@roles_required("ADMIN")
def update_event(event_id):
    event = db.session.get(Event, event_id)
    if not event: return {"error": "Event not found"}, 404
    values, errors = event_values(request.get_json(silent=True), partial=True)
    if errors: return {"error": "Validation failed", "details": errors}, 400
    if "capacity" in values and values["capacity"] < sum(r.status == "ACTIVE" for r in event.registrations):
        return {"error": "Capacity cannot be less than active registrations"}, 409
    for key, value in values.items(): setattr(event, key, value)
    db.session.commit()
    return {"event": event.to_dict()}, 200


@events_bp.delete("/<int:event_id>")
@roles_required("ADMIN")
def delete_event(event_id):
    event = db.session.get(Event, event_id)
    if not event: return {"error": "Event not found"}, 404
    db.session.delete(event); db.session.commit()
    return {"message": "Event deleted"}, 200


@events_bp.get("/<int:event_id>/participants")
@roles_required("ADMIN")
def participants(event_id):
    event = db.session.get(Event, event_id)
    if not event: return {"error": "Event not found"}, 404
    rows = Registration.query.filter_by(event_id=event_id, status="ACTIVE").all()
    return {"participants": [{"registration_id": r.id, "registration_date": r.registration_date.isoformat(), "user": r.user.to_dict()} for r in rows]}, 200
