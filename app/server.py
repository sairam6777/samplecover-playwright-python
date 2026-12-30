"""SampleCover: a fictional health insurance portal used only as a practice target.

Standard library only. State is held in memory.
Seed a defect for practice with the DEFECT environment variable:
    DEFECT=limit | waiting | duplicate
"""
import json
import os
import secrets
import sys
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

STATIC = Path(__file__).parent / "static"
MEMBERS = {"member@example.com": {"password": "Practice123!", "name": "Alex Sample",
                                  "policy_start": "2025-01-01"}}
LIMITS = {"dental": 800, "optical": 300, "physio": 500}
WAITING_DAYS = {"dental": 60, "optical": 180, "physio": 60}
BENEFIT_RATE = 0.6


class Store:
    def __init__(self):
        self.reset()

    def reset(self):
        self.tokens = {}
        self.claims = []

    def used(self, email, category, year):
        return sum(c["benefit"] for c in self.claims
                   if c["email"] == email and c["category"] == category
                   and c["service_date"].startswith(str(year)))


def assess_claim(store, email, payload, today=None):
    """Return (status_code, body) for a claim submission."""
    today = today or date.today()
    defect = os.getenv("DEFECT", "")
    category = payload.get("category")
    if category not in LIMITS:
        return 422, {"error": "Unknown category"}
    try:
        amount = round(float(payload.get("amount")), 2)
        service_date = date.fromisoformat(payload.get("service_date", ""))
    except (TypeError, ValueError):
        return 422, {"error": "Enter a valid amount and service date"}
    if not 0 < amount <= 100000:
        return 422, {"error": "Amount must be between 0.01 and 100000"}
    if service_date > today:
        return 422, {"error": "Service date cannot be in the future"}

    start = date.fromisoformat(MEMBERS[email]["policy_start"])
    if defect != "waiting" and (service_date - start).days < WAITING_DAYS[category]:
        return 422, {"error": "Service is within the waiting period"}

    duplicate = any(c["email"] == email and c["category"] == category
                    and c["amount"] == amount and c["service_date"] == service_date.isoformat()
                    for c in store.claims)
    if defect != "duplicate" and duplicate:
        return 409, {"error": "Duplicate claim"}

    benefit = round(amount * BENEFIT_RATE, 2)
    if defect != "limit":
        remaining = LIMITS[category] - store.used(email, category, service_date.year)
        if remaining <= 0:
            return 422, {"error": "Annual limit reached"}
        benefit = round(min(benefit, remaining), 2)

    claim = {"id": f"CLM-{len(store.claims) + 1:04d}", "email": email, "category": category,
             "amount": amount, "benefit": benefit, "service_date": service_date.isoformat()}
    store.claims.append(claim)
    return 201, claim


def make_server(port=8000):
    store = Store()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _send(self, status, body, content_type="application/json"):
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _json(self):
            try:
                length = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(length) or b"{}")
                return body if isinstance(body, dict) else {}
            except ValueError:
                return {}

        def _member(self):
            token = self.headers.get("Authorization", "").removeprefix("Bearer ")
            return store.tokens.get(token)

        def do_GET(self):
            pages = {"/": "login.html", "/claims": "claims.html"}
            if self.path in pages:
                return self._send(200, (STATIC / pages[self.path]).read_bytes(),
                                  "text/html; charset=utf-8")
            email = self._member()
            if self.path in ("/api/claims", "/api/policy"):
                if not email:
                    return self._send(401, {"error": "Not signed in"})
                if self.path == "/api/claims":
                    return self._send(200, [c for c in store.claims if c["email"] == email])
                year = date.today().year
                return self._send(200, {
                    "name": MEMBERS[email]["name"],
                    "remaining": {k: round(v - store.used(email, k, year), 2)
                                  for k, v in LIMITS.items()}})
            self._send(404, {"error": "Not found"})

        def do_POST(self):
            body = self._json()
            if self.path == "/api/login":
                member = MEMBERS.get(str(body.get("email")))
                if not member or member["password"] != body.get("password"):
                    return self._send(401, {"error": "Invalid email or password"})
                token = secrets.token_hex(16)
                store.tokens[token] = body["email"]
                return self._send(200, {"token": token})
            if self.path == "/api/test/reset":
                store.reset()
                return self._send(200, {"ok": True})
            if self.path == "/api/claims":
                email = self._member()
                if not email:
                    return self._send(401, {"error": "Not signed in"})
                return self._send(*assess_claim(store, email, body))
            self._send(404, {"error": "Not found"})

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"SampleCover practice portal on http://127.0.0.1:{port}")
    make_server(port).serve_forever()
