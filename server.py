"""Python Flask WebApp Authgear integration example
"""

import json
from os import environ as env
from urllib.parse import urlencode

from authlib.integrations.flask_client import OAuth
from cachelib.file import FileSystemCache
from dotenv import find_dotenv, load_dotenv
from flask import Flask, redirect, render_template, session, url_for
from flask_session import Session

ENV_FILE = find_dotenv()
if ENV_FILE:
    load_dotenv(ENV_FILE)

app = Flask(__name__)
app.secret_key = env.get("APP_SECRET_KEY")
app.config.from_object('config')

# Keep the session, and the tokens in it, on the server. The browser only
# gets a random session ID, so it cannot read the tokens.
app.config.update(
    SESSION_TYPE="cachelib",
    SESSION_CACHELIB=FileSystemCache(cache_dir="flask_session", threshold=500),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)
Session(app)


def save_token(token, refresh_token=None, access_token=None):
    session["token"] = token


oauth = OAuth(app)

oauth.register(
    "authgear",
    client_kwargs={
        "scope": "openid offline_access",
        "grant_type": "authorization_code"
    },
    server_metadata_url=f'{env.get("AUTHGEAR_DOMAIN")}/.well-known/openid-configuration',
    # Authlib reads the stored token, refreshes it when it is about to expire,
    # and calls update_token so the refreshed token is saved.
    fetch_token=lambda: session.get("token"),
    update_token=save_token,
)


@app.route("/")
def home():
    user = session.get("user")
    return render_template(
        "home.html",
        user=user,
        pretty=json.dumps(user, indent=4),
    )

@app.route("/user")
def user():
    if "token" not in session:
        return redirect("/login")
    response = oauth.authgear.get(env.get("AUTHGEAR_DOMAIN") + "/oauth2/userinfo")
    profile = response.json()
    return json.dumps(profile, indent=4)


@app.route("/callback", methods=["GET", "POST"])
def callback():
    token = oauth.authgear.authorize_access_token(client_id=env.get("AUTHGEAR_CLIENT_ID"), client_secret=env.get("AUTHGEAR_CLIENT_SECRET"))
    save_token(token)
    # Claims from the ID token, which Authlib has already validated.
    session["user"] = token["userinfo"]
    return redirect("/")


@app.route("/login")
def login():
    return oauth.authgear.authorize_redirect(
        redirect_uri=url_for("callback", _external=True)
    )


@app.route("/logout")
def logout():
    id_token = session.get("token", {}).get("id_token")
    session.clear()
    # End the Authgear session too, then come back to the home page.
    params = {"post_logout_redirect_uri": url_for("home", _external=True)}
    if id_token:
        params["id_token_hint"] = id_token
    end_session = oauth.authgear.load_server_metadata()["end_session_endpoint"]
    return redirect(f"{end_session}?{urlencode(params)}")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=env.get("PORT", 3000))
