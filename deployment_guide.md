# Deployment Guide — CH-07 Cookie Heist

## Overview
Flask web app. No reverse proxy needed for local/CTF-platform deployment (`nginx.conf`
included only for structural consistency and is not currently used).

## Prerequisites
- Docker (or Python 3.11 + pip for local run)
- Port 5000 free on host

## Build & Run (Docker)
```bash
docker build -t ch07-cookie-heist .
docker run -p 5000:5000 ch07-cookie-heist
```

## Build & Run (Local)
```bash
pip install -r requirements.txt
python app.py
```
Accessible at `http://127.0.0.1:5000`.

## Fixed During Standardization
The Dockerfile originally declared `EXPOSE 5002`, inconsistent with the app's actual
port (5000, confirmed in `app.py` and in the QA report's test commands). Corrected to
`EXPOSE 5000` in this copy.

## Known Cleanup Item (non-blocking)
`app.py` renders all pages via inline `render_template_string()`. The `templates/`
folder (`login.html`, `dashboard.html`, `denied.html`, `admin.html`) shipped alongside
it is dead code — never referenced anywhere in `app.py`. Moved to `08_archive/retired_files/`
during standardization since it isn't part of the live app; harmless either way since it
only contains unused Jinja placeholders, no literal flag text.

## Reset Procedure
`docker restart <container>` — stateless service.

## Troubleshooting
| Symptom | Likely Cause |
|---|---|
| Port already in use | Something else already bound to 5000 |
| "Invalid Session" error page | Malformed/non-Base64 cookie value (expected behavior) |
