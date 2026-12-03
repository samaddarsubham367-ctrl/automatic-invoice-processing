import os
from functools import wraps
from flask import session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash

ADMIN_USER = os.environ.get("APP_USER", "admin")
# Set APP_PASSWORD as an environment variable before giving the app to a client.
ADMIN_HASH = generate_password_hash(os.environ.get("APP_PASSWORD", "admin123"))


def check_login(username, password):
    return username == ADMIN_USER and check_password_hash(ADMIN_HASH, password)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped