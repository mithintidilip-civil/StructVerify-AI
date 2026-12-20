"""Secure local web server and API proxy for StructVerify AI.

Serves the static 3D web platform while keeping GROQ_API_KEY strictly on the server:
- Blocks HTTP access to sensitive dotfiles (.env, .git, .streamlit, *.py, *.pyc).
- Exposes POST /api/chat with strict origin checking, rate limiting, payload caps,
  and an explicit model allowlist so visitors cannot abuse or extract the API key.
"""

import json
import os
import time
import urllib.error
import urllib.request
from collections import defaultdict, deque
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from env_vault import load_secure_env

PORT = int(os.getenv("PORT", "8080"))
HOST = os.getenv("HOST", "127.0.0.1")

ALLOWED_MODELS = {
    "qwen-2.5-32b",
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "mixtral-8x7b-32768",
    "qwen/qwen3.8-27b",
}

MAX_BODY_BYTES = 16 * 1024  # 16 KB cap per request
RATE_LIMIT_WINDOW_SEC = 60
RATE_LIMIT_MAX_REQ = 20

# In-memory per-IP sliding window rate limiter
_RATE_BUCKETS = defaultdict(deque)

BLOCKED_PREFIXES = ("/.env", "/.git", "/.streamlit", "/ai/", "/engineering/", "/verification/", "/evaluation/", "/tests/", "/api/")
BLOCKED_EXTENSIONS = (".py", ".pyc", ".env", ".enc", ".key", ".pem", ".toml", ".log")


def _load_server_config():
    """Load API key and base URL from DPAPI vault or environment without exposing them."""
    cfg = load_secure_env()
    api_key = cfg.get("GROQ_API_KEY") or cfg.get("OPENAI_API_KEY") or ""
    base_url = cfg.get("OPENAI_BASE_URL", "https://api.groq.com/openai/v1")
    allowed_origin = cfg.get("ALLOWED_ORIGIN", "")

    if not base_url.startswith("https://"):
        base_url = "https://api.groq.com/openai/v1"

    return api_key, base_url.rstrip("/"), allowed_origin


class SecureStructVerifyHandler(SimpleHTTPRequestHandler):
    """HTTP handler that blocks sensitive files and proxies /api/chat securely."""

    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-XSS-Protection", "1; mode=block")
        super().end_headers()

    def _is_blocked_path(self, path: str) -> bool:
        clean = path.split("?", 1)[0].lower()
        if any(clean.startswith(prefix) for prefix in BLOCKED_PREFIXES):
            return True
        if any(clean.endswith(ext) for ext in BLOCKED_EXTENSIONS):
            return True
        if "/." in clean:
            return True
        return False

    def _send_json(self, status: int, payload: dict):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _check_rate_limit(self, client_ip: str) -> bool:
        now = time.time()
        bucket = _RATE_BUCKETS[client_ip]
        while bucket and now - bucket[0] > RATE_LIMIT_WINDOW_SEC:
            bucket.popleft()
        if len(bucket) >= RATE_LIMIT_MAX_REQ:
            return False
        bucket.append(now)
        return True

    def _check_origin(self, allowed_origin: str) -> bool:
        origin = self.headers.get("Origin", "")
        if not origin:
            return True
        if allowed_origin and origin == allowed_origin:
            return True
        return origin.startswith(("http://localhost:", "http://127.0.0.1:"))

    def do_GET(self):
        if self._is_blocked_path(self.path):
            self._send_json(403, {"error": "Access denied"})
            return
        super().do_GET()

    def do_POST(self):
        if self.path.split("?", 1)[0] != "/api/chat":
            self._send_json(404, {"error": "Endpoint not found"})
            return

        api_key, base_url, allowed_origin = _load_server_config()

        if not self._check_origin(allowed_origin):
            self._send_json(403, {"error": "Origin not permitted"})
            return

        client_ip = self.client_address[0]
        if not self._check_rate_limit(client_ip):
            self._send_json(429, {"error": "Rate limit exceeded. Please wait before retrying."})
            return

        if not api_key or api_key in ("gsk_your_groq_api_key_here", "YOUR_GROQ_API_KEY_HERE"):
            self._send_json(503, {"error": "Server API key not configured"})
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json(400, {"error": "Invalid Content-Length"})
            return

        if content_length <= 0 or content_length > MAX_BODY_BYTES:
            self._send_json(413, {"error": "Request body missing or exceeds 16 KB limit"})
            return

        try:
            raw_body = self.rfile.read(content_length)
            data = json.loads(raw_body.decode("utf-8"))
        except Exception:
            self._send_json(400, {"error": "Invalid JSON payload"})
            return

        model = data.get("model", "llama-3.3-70b-versatile")
        if model not in ALLOWED_MODELS:
            model = "llama-3.3-70b-versatile"

        messages = data.get("messages")
        if not isinstance(messages, list) or not (1 <= len(messages) <= 8):
            self._send_json(400, {"error": "Invalid messages array"})
            return

        sanitized_messages = []
        for m in messages:
            if not isinstance(m, dict):
                continue
            role = m.get("role")
            content = m.get("content")
            if role in ("system", "user", "assistant") and isinstance(content, str):
                sanitized_messages.append({"role": role, "content": content[:4000]})

        if not sanitized_messages:
            self._send_json(400, {"error": "No valid messages provided"})
            return

        upstream_payload = json.dumps({
            "model": model,
            "messages": sanitized_messages,
            "temperature": 0.2,
            "max_tokens": 800,
        }).encode("utf-8")

        req = urllib.request.Request(
            f"{base_url}/chat/completions",
            data=upstream_payload,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
        )

        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                resp_data = json.loads(resp.read().decode("utf-8"))
            self._send_json(200, {
                "choices": resp_data.get("choices", []),
                "model": resp_data.get("model", model),
            })
        except urllib.error.HTTPError as err:
            self._send_json(502, {"error": f"Upstream AI service error ({err.code})"})
        except Exception:
            self._send_json(502, {"error": "Upstream AI service unavailable"})


if __name__ == "__main__":
    httpd = ThreadingHTTPServer((HOST, PORT), SecureStructVerifyHandler)
    print(f"StructVerify AI Secure Server listening on http://{HOST}:{PORT}")
    print("API key is isolated on the server; sensitive files (.env, *.py) are blocked.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        httpd.server_close()

