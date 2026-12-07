# Link in Bio

> Project #40 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A self-hosted alternative to Linktree: one public page, your links, and click
counts you actually own.

## Features

- Public profile page with avatar, bio and link buttons
- Admin page to add, hide and delete links
- Every click is counted through `/go/<id>`, then redirected
- Keyboard/URL-safe validation (adds `https://` when missing)
- SQLite storage, no external service
- Responsive dark UI

## Install and run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python app.py
```

- Public page: http://127.0.0.1:5000
- Admin: http://127.0.0.1:5000/admin

## API

| Method | Path | Purpose |
|--------|------|---------|
| `GET` | `/api/links` | List links with clicks |
| `POST` | `/api/links` | Create `{label, url}` |
| `PATCH` | `/api/links/<id>` | Toggle `{active: false}` |
| `DELETE` | `/api/links/<id>` | Delete |
| `GET` | `/go/<id>` | Count click and redirect |

Clicks go through the redirect endpoint rather than straight to the target, which
is what makes counting possible:

```python
connection.execute("UPDATE links SET clicks = clicks + 1 WHERE id = ?", (link_id,))
return redirect(row["url"], code=302)
```

## Test

```bash
python -m unittest -v
```

## Layout

| File | Purpose |
|------|---------|
| `app.py` | Links, redirects and click counts |
| `templates/public.html` | Public profile page |
| `templates/admin.html` | Link manager |
| `static/style.css` | Styling |
| `test_app.py` | Tests |

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 2: Real Projects.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/link-in-bio)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t link-in-bio .
docker run -p 8000:8000 -e PORT=8000 link-in-bio
```
