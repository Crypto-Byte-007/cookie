from flask import Flask, request, redirect, make_response, render_template_string
import base64
import json

app = Flask(__name__)

FLAG = "NGCTF{c00k13_h31st_ph4nt0m_n0d3}"

# -----------------------------
# Templates
# -----------------------------

LOGIN_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>BLACK CIPHER Portal</title>
    <style>
        body{
            background:#0d1117;
            color:#c9d1d9;
            font-family:Arial;
            padding:40px;
        }

        .box{
            width:350px;
            margin:auto;
            background:#161b22;
            padding:25px;
            border-radius:10px;
        }

        input{
            width:100%;
            padding:10px;
            margin-top:10px;
            background:#0d1117;
            border:1px solid #30363d;
            color:white;
        }

        button{
            margin-top:15px;
            width:100%;
            padding:10px;
            background:#238636;
            border:none;
            color:white;
            cursor:pointer;
        }

        .note{
            margin-top:20px;
            font-size:12px;
            color:gray;
        }
    </style>
</head>

<body>

<div class="box">

    <h2>PHANTOM NODE Login</h2>

    <form method="POST">

        <input type="text"
               name="username"
               placeholder="Operator ID"
               required>

        <button type="submit">
            Authenticate
        </button>

    </form>

    <div class="note">
        Internal relay synchronization active...
    </div>

</div>

</body>
</html>
"""

DASHBOARD_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Dashboard</title>

    <style>

        body{
            background:#0d1117;
            color:#c9d1d9;
            font-family:Arial;
            padding:40px;
        }

        .panel{
            background:#161b22;
            padding:25px;
            border-radius:10px;
        }

        .warning{
            color:#ff7b72;
        }

        .success{
            color:#3fb950;
        }

        ul{
            margin-top:15px;
        }

    </style>

</head>

<body>

<div class="panel">

<h1>BLACK CIPHER Operations Panel</h1>

<hr>

<p><b>Username:</b> {{ username }}</p>
<p><b>Role:</b> {{ role }}</p>
<p><b>Node:</b> {{ node }}</p>
<p><b>Integrity:</b> {{ integrity }}</p>

<hr>

<h3>Operational Resources</h3>

<ul>
    <li>backup_config.bak</li>
    <li>archive_logs.zip</li>
    <li>internal-relay.phantom.local</li>
</ul>

<hr>

<h3>Node Activity</h3>

<ul>
    <li>relay sync completed</li>
    <li>node heartbeat active</li>
    <li>archive backup pending</li>
    <li>phantom tunnel stabilized</li>
    <li>operator uplink verified</li>
</ul>

<hr>

{% if denied %}

<p class="warning">
403 — Unauthorized operational node
</p>

<p>
Admin access restricted to trusted infrastructure nodes.
</p>

{% else %}

<p class="success">
Operator access level confirmed.
</p>

{% endif %}

<!-- Trusted nodes: PHANTOM-ADMIN -->

</div>

</body>
</html>
"""

ADMIN_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>BLACK CIPHER ADMIN</title>

    <style>

        body{
            background:black;
            color:#00ff88;
            font-family:Consolas;
            padding:40px;
        }

        .terminal{
            border:1px solid #00ff88;
            padding:25px;
        }

    </style>

</head>

<body>

<div class="terminal">

<h1>BLACK CIPHER — INTERNAL ADMIN PANEL</h1>

<hr>

<p>Trusted Node Confirmed.</p>

<p>Operator: {{ username }}</p>

<p>Infrastructure Status: ACTIVE</p>

<hr>

<h2>Classified Relay Log</h2>

<pre>
[PHANTOM NODE]
Relay synchronization completed.
Internal archive replication successful.
Shadow routing operational.

FLAG:
{{ flag }}
</pre>

<hr>

<p>
Next Infrastructure:
internal-relay.phantom.local
</p>

</div>

</body>
</html>
"""

# -----------------------------
# Helpers
# -----------------------------

def encode_session(data):
    return base64.b64encode(
        json.dumps(data).encode()
    ).decode()


def decode_session(cookie):

    decoded = base64.b64decode(cookie).decode()

    return json.loads(decoded)


@app.after_request
def add_security_headers(response):
    response.headers["Server"] = "nginx/1.18"
    response.headers["X-Powered-By"] = "Express"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin"
    response.headers["Cache-Control"] = "no-store"
    return response


# -----------------------------
# Routes
# -----------------------------

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")

        session_data = {
            "username": username,
            "role": "operator",
            "node": "PHANTOM-7",
            "integrity": "sha256_verified",
            "access": "limited"
        }

        encoded_cookie = encode_session(session_data)

        response = make_response(
            redirect("/dashboard")
        )

        response.set_cookie(
            "session",
            encoded_cookie
        )

        return response

    return render_template_string(LOGIN_PAGE)


@app.route("/dashboard")
def dashboard():

    cookie = request.cookies.get("session")

    if not cookie:
        return redirect("/")

    try:

        data = decode_session(cookie)

        username = data.get("username")
        role = data.get("role")
        node = data.get("node")
        integrity = data.get("integrity")

        # ------------------------------------
        # REAL VULNERABILITY
        # Backend trusts NODE value
        # ------------------------------------

        if node == "PHANTOM-ADMIN":

            return render_template_string(
                ADMIN_PAGE,
                username=username,
                flag=FLAG
            )

        return render_template_string(
            DASHBOARD_PAGE,
            username=username,
            role=role,
            node=node,
            integrity=integrity,
            denied=True
        )

    except Exception as e:

        return f"""
        <h2>Invalid Session</h2>
        <pre>{str(e)}</pre>
        """


@app.route("/logout")
def logout():

    response = make_response(
        redirect("/")
    )

    response.set_cookie(
        "session",
        "",
        expires=0
    )

    return response


# -----------------------------
# Main
# -----------------------------

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )