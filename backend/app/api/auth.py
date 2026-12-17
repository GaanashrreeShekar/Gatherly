from flask import Blueprint, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from sqlalchemy.exc import IntegrityError
from app import db
from app.models import User
from app.services.validation import valid_email

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/signup")
def signup():
    data = request.get_json(silent=True)
    if not isinstance(data, dict): return {"error": "Expected a JSON object"}, 400
    name, email, password = data.get("name"), data.get("email"), data.get("password")
    errors = {}
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 120: errors["name"] = "Name is required (up to 120 characters)."
    if not valid_email(email): errors["email"] = "A valid email is required."
    if not isinstance(password, str) or len(password) < 8 or len(password) > 128: errors["password"] = "Password must be 8 to 128 characters."
    if errors: return {"error": "Validation failed", "details": errors}, 400
    email = email.strip().lower()
    if User.query.filter_by(email=email).first(): return {"error": "Email is already registered"}, 409
    user = User(name=name.strip(), email=email, role="USER")
    user.set_password(password)
    db.session.add(user)
    try: db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return {"error": "Email is already registered"}, 409
    return {"user": user.to_dict()}, 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not valid_email(data.get("email")) or not isinstance(data.get("password"), str):
        return {"error": "Valid email and password are required"}, 400
    user = User.query.filter_by(email=data["email"].strip().lower()).first()
    if not user or not user.check_password(data["password"]): return {"error": "Invalid email or password"}, 401
    token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    return {"access_token": token, "token_type": "Bearer", "user": user.to_dict()}, 200


@auth_bp.get("/me")
@jwt_required()
def me():
    user = db.session.get(User, int(get_jwt_identity()))
    if not user: return {"error": "User not found"}, 404
    return {"user": user.to_dict()}, 200
