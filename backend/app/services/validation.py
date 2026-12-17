from datetime import date, time
from urllib.parse import urlparse
import re


def required_text(data, key, maximum, errors, allow_empty=False):
    value = data.get(key)
    if not isinstance(value, str) or (not allow_empty and not value.strip()):
        errors[key] = "This field is required and must be text."
    elif len(value.strip()) > maximum:
        errors[key] = f"Must be at most {maximum} characters."
    else:
        return value.strip()


def event_values(data, partial=False):
    if not isinstance(data, dict):
        return None, {"body": "Expected a JSON object."}
    errors, out = {}, {}
    for key, limit in (("title", 200), ("description", 10000), ("category", 100), ("venue", 255)):
        if key in data or not partial:
            out[key] = required_text(data, key, limit, errors, key == "description")
    for key, parser in (("event_date", date.fromisoformat), ("event_time", time.fromisoformat)):
        if key in data or not partial:
            value = data.get(key)
            try:
                if not isinstance(value, str): raise ValueError()
                out[key] = parser(value)
            except ValueError:
                errors[key] = "Use ISO format (YYYY-MM-DD for date, HH:MM for time)."
    if "capacity" in data or not partial:
        value = data.get("capacity")
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            errors["capacity"] = "Must be a positive integer."
        else: out["capacity"] = value
    if "image_url" in data or not partial:
        value = data.get("image_url")
        if value is not None and value != "" and (not isinstance(value, str) or len(value) > 2048 or urlparse(value).scheme not in {"http", "https"} or not urlparse(value).netloc):
            errors["image_url"] = "Must be a valid HTTP or HTTPS URL."
        else: out["image_url"] = value or None
    return out, errors


def valid_email(value):
    return isinstance(value, str) and len(value) <= 255 and re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value.strip()) is not None
