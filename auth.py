import os
from flask import request, Response
from werkzeug.security import generate_password_hash, check_password_hash

users = {
    "admin": (generate_password_hash(os.environ["SNA_ADMIN_PASSWORD"]), "admin"),
    "viewer": (generate_password_hash(os.environ["SNA_VIEWER_PASSWORD"]), "viewer")
}

def protect():
    auth = request.authorization
    if not auth or auth.username not in users:
        return Response("Login required", 401, {
            "WWW-Authenticate": 'Basic realm="SNA18"'
        })

    password, role = users[auth.username]

    if not check_password_hash(password, auth.password or ""):
        return Response("Invalid credentials", 401, {
            "WWW-Authenticate": 'Basic realm="SNA18"'
        })

    if request.path == "/api/diagnose" and role != "admin":
        return Response("Access denied", 403)
