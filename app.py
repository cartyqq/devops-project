"""A tiny visit counter. Run with python app.py."""
import json
import os
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

REMOTE = bool(os.getenv("PGHOST"))
if REMOTE:
    import psycopg
    from redis import Redis
    cache = Redis(host="redis", socket_timeout=2, socket_connect_timeout=2)


def query(increment=False):
    db = psycopg.connect(connect_timeout=3) if REMOTE else sqlite3.connect("visits.db")
    try:
        with db:
            if REMOTE:
                cache.ping()
            if increment:
                return db.execute("UPDATE visits SET n=n+1 RETURNING n").fetchone()[0]
            return db.execute("SELECT n FROM visits").fetchone()[0]
    finally:
        db.close()


def init():
    db = psycopg.connect() if REMOTE else sqlite3.connect("visits.db")
    try:
        with db:
            db.execute("CREATE TABLE IF NOT EXISTS visits (id INTEGER PRIMARY KEY, n BIGINT NOT NULL)")
            db.execute("INSERT INTO visits VALUES (1,0) ON CONFLICT DO NOTHING")
    finally:
        db.close()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, mime = 200, "application/json"
        try:
            if self.path == "/":
                n = query(True)
                if REMOTE:
                    cache.incr("since_redis_start")
                body = json.dumps({"visits": n})
            elif self.path == "/health":
                query()
                body = '{"status":"ok"}'
            elif self.path == "/metrics":
                mime = "text/plain; version=0.0.4"
                body = f"lab_visits_total {query()}\n"
                if REMOTE:
                    body += f"lab_redis_visits {int(cache.get('since_redis_start') or 0)}\n"
            else:
                status, body = 404, '{"error":"unknown route"}'
        except Exception as exc:
            self.log_error("%s", type(exc).__name__)
            status, body = 503, '{"status":"unavailable"}'
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.end_headers()
        self.wfile.write(body.encode())


if __name__ == "__main__":
    init()
    host = "0.0.0.0" if REMOTE else "127.0.0.1"
    print(f"Serving on http://{host}:8000", flush=True)
    ThreadingHTTPServer((host, 8000), Handler).serve_forever()
