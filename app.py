import os
import secrets

from flask import Flask, abort, request, session

from backend.routes import close_db, init_db
from backend.routes.explore_routes import explore_bp
from backend.routes.main_routes import main_bp
from backend.routes.owner_routes import owner_bp

app = Flask(
    __name__,
    template_folder="frontend/templates",
    static_folder="frontend/static",
)
app.secret_key = os.environ.get("SECRET_KEY", "findhouse-dev-secret-key-change-in-vercel")


def generate_csrf_token():
    token = session.get("csrf")
    if not token:
        token = secrets.token_hex(16)
        session["csrf"] = token
    return token


@app.context_processor
def inject_csrf():
    return {"csrf_token": generate_csrf_token}


@app.before_request
def check_csrf():
    if request.method == "POST":
        sent_token = request.form.get("csrf", "")
        session_token = session.get("csrf", "")
        if not sent_token or sent_token != session_token:
            abort(400)


app.register_blueprint(main_bp)
app.register_blueprint(owner_bp)
app.register_blueprint(explore_bp)
app.teardown_appcontext(close_db)

init_db()

if __name__ == "__main__":
    app.run(debug=True)