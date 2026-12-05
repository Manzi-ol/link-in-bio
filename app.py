#!/usr/bin/env python3
"""A self-hosted link-in-bio page with click counts.

Project #40 - Manzi's 100 GitHub Projects Roadmap
"""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path

from flask import Flask, g, jsonify, redirect, render_template, request

DB_PATH = Path(os.environ.get("LINKS_DB", "links.db"))
PROFILE = {
    "name": "Manzi",
    "handle": "@Manzi-ol",
    "bio": "Computer Engineering student building 100 projects in public. React, Python, Django and AI.",
}

app = Flask(__name__)


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exception=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS links (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                label TEXT NOT NULL,
                url TEXT NOT NULL,
                clicks INTEGER NOT NULL DEFAULT 0,
                active INTEGER NOT NULL DEFAULT 1,
                position INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def clean_url(raw: str) -> str:
    url = (raw or "").strip()
    if not url:
        raise ValueError("URL is required")
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url


def serialize(row: sqlite3.Row) -> dict:
    item = dict(row)
    item["active"] = bool(item["active"])
    return item


@app.get("/")
def public_page():
    rows = get_db().execute(
        "SELECT * FROM links WHERE active = 1 ORDER BY position, id"
    ).fetchall()
    return render_template("public.html", profile=PROFILE, links=[serialize(row) for row in rows])


@app.get("/admin")
def admin_page():
    return render_template("admin.html", profile=PROFILE)


@app.get("/api/links")
def list_links():
    rows = get_db().execute("SELECT * FROM links ORDER BY position, id").fetchall()
    return jsonify([serialize(row) for row in rows])


@app.post("/api/links")
def create_link():
    data = request.get_json(silent=True) or {}
    label = (data.get("label") or "").strip()
    if not label:
        return jsonify(error="label is required"), 400
    try:
        url = clean_url(data.get("url"))
    except ValueError as error:
        return jsonify(error=str(error)), 400

    connection = get_db()
    position = connection.execute("SELECT COALESCE(MAX(position), 0) + 1 FROM links").fetchone()[0]
    cursor = connection.execute(
        "INSERT INTO links (label, url, position) VALUES (?, ?, ?)", (label, url, position)
    )
    connection.commit()
    row = connection.execute("SELECT * FROM links WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return jsonify(serialize(row)), 201


@app.patch("/api/links/<int:link_id>")
def update_link(link_id: int):
    data = request.get_json(silent=True) or {}
    connection = get_db()
    row = connection.execute("SELECT * FROM links WHERE id = ?", (link_id,)).fetchone()
    if row is None:
        return jsonify(error="Not found"), 404

    if "active" in data:
        connection.execute(
            "UPDATE links SET active = ? WHERE id = ?", (1 if data["active"] else 0, link_id)
        )
        connection.commit()

    row = connection.execute("SELECT * FROM links WHERE id = ?", (link_id,)).fetchone()
    return jsonify(serialize(row))


@app.delete("/api/links/<int:link_id>")
def delete_link(link_id: int):
    connection = get_db()
    cursor = connection.execute("DELETE FROM links WHERE id = ?", (link_id,))
    connection.commit()
    if cursor.rowcount == 0:
        return jsonify(error="Not found"), 404
    return "", 204


@app.get("/go/<int:link_id>")
def go(link_id: int):
    connection = get_db()
    row = connection.execute("SELECT * FROM links WHERE id = ?", (link_id,)).fetchone()
    if row is None or not row["active"]:
        return jsonify(error="Link not found"), 404
    connection.execute("UPDATE links SET clicks = clicks + 1 WHERE id = ?", (link_id,))
    connection.commit()
    return redirect(row["url"], code=302)


init_db()

if __name__ == "__main__":
    app.run(debug=True)