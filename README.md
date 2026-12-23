# Add Authentication to a Python Flask Web App with Authgear

This sample demonstrates how to add authentication to a Python web app built with [Flask](https://flask.palletsprojects.com/) using [Authgear](https://www.authgear.com/) as an OpenID Connect provider.

## What is Authgear?

[Authgear](https://www.authgear.com/) is an Identity-as-a-Service (IDaaS) platform that acts as a **gatekeeper to the resources** you provide to customers through web apps, mobile apps, APIs, and more. It handles authorization via [OAuth 2.0](https://oauth.net/2/), and the [OpenID Connect](https://openid.net/developers/how-connect-works/) layer on top adds authentication to secure your users' digital identities.

## What this example shows

- Logging a user in through Authgear's hosted login page
- Handling the OAuth 2.0 authorization-code callback
- Reading the authenticated user's profile from the `/userinfo` endpoint
- Refreshing an expired access token and saving the new one in the session
- Logging a user out

## Prerequisites

Before you get started, you will need the following:

- A **free Authgear account**. [Sign up](https://accounts.portal.authgear.com/signup) if you don't have one already.
- An [Authgear OIDC Client application](https://docs.authgear.com/how-to-guide/authenticate/oidc-provider#setting-up-authgear-in-the-portal) to use as your OpenID Connect provider.
- [Python](https://www.python.org/downloads/) 3.11 or above installed on your machine (this example is tested with Python 3.12).
- [pip](https://pip.pypa.io/en/stable/installation/) to install the project's dependencies.

## Getting started

### 1. Clone the project

```bash
git clone https://github.com/authgear/authgear-example-python-flask.git
cd authgear-example-python-flask
```

### 2. Configure your environment

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Then fill in the values from your Authgear OIDC client app:

| Variable | Description |
| --- | --- |
| `AUTHGEAR_CLIENT_ID` | The client ID of your Authgear application. |
| `AUTHGEAR_CLIENT_SECRET` | The client secret of your Authgear application. |
| `AUTHGEAR_DOMAIN` | Your Authgear app endpoint, e.g. `https://your-project.authgear.cloud`. |
| `APP_SECRET_KEY` | A random string used to sign the Flask session. Generate one with `openssl rand -hex 32`. |

In the Authgear Portal, add `http://localhost:3000/callback` to your client app's **Authorized Redirect URIs** and `http://localhost:3000/` to its **Post Logout Redirect URIs**.

### 3. Install dependencies and run

We recommend using a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python server.py
```

The app will be served at [http://localhost:3000/](http://localhost:3000/).

## Running with Docker

Alternatively, you can run the example in a container. With your `.env` file in place:

```bash
# macOS / Linux
./exec.sh

# Windows (PowerShell)
./exec.ps1
```

This builds the image and runs it, mapping the app to [http://localhost:3000/](http://localhost:3000/).

## How it works

The app defines a handful of routes in `server.py`:

| Route | Description |
| --- | --- |
| `/` | Home page. Shows the signed-in user's ID token claims. |
| `/login` | Redirects to Authgear's hosted login page. |
| `/callback` | Handles the OAuth 2.0 redirect and stores the tokens in the session. |
| `/user` | Fetches and displays the authenticated user's profile from the `/userinfo` endpoint. |
| `/logout` | Clears the session, ends the Authgear session and returns to the home page. |

Authentication is handled by [Authlib](https://docs.authlib.org/), which discovers Authgear's endpoints automatically from the OpenID Connect configuration at `{AUTHGEAR_DOMAIN}/.well-known/openid-configuration`.

The session is stored on the server with [Flask-Session](https://flask-session.readthedocs.io/) (in the `flask_session/` folder), so the browser's session cookie holds only a random ID, not the tokens. Flask's default session is a signed cookie that the browser can read. For several servers, switch Flask-Session to a shared store such as Redis.
