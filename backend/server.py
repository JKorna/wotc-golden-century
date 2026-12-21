"""Zero-dependency Python 3.11 HTTP/JSON server exposing the exact FastAPI contract.

Used automatically by server.ts inside containers where pip/FastAPI are not preinstalled.
For production FastAPI deployment, run: uvicorn backend.fastapi_app:app --port 8000
"""

import json
import os
import re
import sys
import threading
import time
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, unquote

sys.path.insert(0, os.path.dirname(__file__))
from engine import GAME_MANAGER, get_rules_bundle


def _tick_loop():
    while True:
        time.sleep(1.0)
        try:
            GAME_MANAGER.check_ticks()
        except Exception as exc:
            print(f"[tick] error: {exc}", flush=True)


class WotcHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return  # Keep stdout clean

    def _send(self, status: int, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw) if raw else {}

    def do_OPTIONS(self):
        self._send(200, {"ok": True})

    def do_GET(self):
        path = urlparse(self.path).path
        try:
            if path == "/api/health":
                return self._send(200, {"ok": True, "engine": "wotc-gc-python"})
            if path == "/api/rules":
                return self._send(200, get_rules_bundle())
            if path == "/api/instances":
                return self._send(200, {"instances": GAME_MANAGER.list_instances()})
            m = re.fullmatch(r"/api/instances/([^/]+)", path)
            if m:
                inst = GAME_MANAGER.get_instance(unquote(m.group(1)))
                if not inst:
                    return self._send(404, {"detail": "Instance not found"})
                return self._send(200, inst)
            return self._send(404, {"detail": "Not found"})
        except Exception as e:
            return self._send(500, {"detail": str(e)})

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            body = self._read_json()
            if path == "/api/instances":
                inst = GAME_MANAGER.create_instance(
                    name=body.get("name", "New Campaign"),
                    tick_rate_seconds=body.get("tick_rate_seconds", 120),
                    host_clan=body.get("host_clan"),
                    player_name=body.get("player_name", "Khan"),
                    custom_setup=body.get("custom_setup"),
                )
                return self._send(200, inst)

            m = re.fullmatch(r"/api/instances/([^/]+)/join", path)
            if m:
                inst = GAME_MANAGER.join_instance(unquote(m.group(1)), body["clan_name"], body.get("player_name", "Khan"), body.get("custom_setup"))
                return self._send(200, inst)

            m = re.fullmatch(r"/api/instances/([^/]+)/tick-rate", path)
            if m:
                inst = GAME_MANAGER.update_tick_rate(unquote(m.group(1)), body.get("tick_rate_seconds", 0))
                return self._send(200, inst)

            m = re.fullmatch(r"/api/instances/([^/]+)/orders", path)
            if m:
                res = GAME_MANAGER.submit_orders(unquote(m.group(1)), body["clan_name"], body.get("orders", {}), body.get("target_turn"))
                return self._send(200, res)

            m = re.fullmatch(r"/api/instances/([^/]+)/advance", path)
            if m:
                inst = GAME_MANAGER.force_advance_turn(unquote(m.group(1)))
                return self._send(200, inst)

            m = re.fullmatch(r"/api/instances/([^/]+)/inventory/move", path)
            if m:
                inst = GAME_MANAGER.move_inventory_item(unquote(m.group(1)), body["clan_name"], body)
                return self._send(200, inst)

            m = re.fullmatch(r"/api/instances/([^/]+)/battles", path)
            if m:
                res = GAME_MANAGER.launch_battle(unquote(m.group(1)), body)
                return self._send(200, res)

            m = re.fullmatch(r"/api/instances/([^/]+)/chat", path)
            if m:
                msg = GAME_MANAGER.post_chat(
                    unquote(m.group(1)),
                    body["sender_clan"],
                    body.get("sender_name", ""),
                    body.get("channel", "IC Council"),
                    body.get("text", ""),
                    body.get("recipient_clan"),
                )
                return self._send(200, msg)

            m = re.fullmatch(r"/api/instances/([^/]+)/council/motions", path)
            if m:
                inst = GAME_MANAGER.create_motion(unquote(m.group(1)), body["clan_name"], body["title"], body.get("type", "Censure"), body["target_clan"])
                return self._send(200, inst)

            m = re.fullmatch(r"/api/instances/([^/]+)/council/motions/([^/]+)/vote", path)
            if m:
                inst = GAME_MANAGER.vote_motion(unquote(m.group(1)), unquote(m.group(2)), body["clan_name"], body.get("vote", "for"))
                return self._send(200, inst)

            m = re.fullmatch(r"/api/instances/([^/]+)/tax", path)
            if m:
                inst = GAME_MANAGER.set_tax(unquote(m.group(1)), body["clan_name"], body["enclave_id"], body["tax_level"])
                return self._send(200, inst)

            m = re.fullmatch(r"/api/instances/([^/]+)/caste/upgrade", path)
            if m:
                inst = GAME_MANAGER.upgrade_caste(unquote(m.group(1)), body["clan_name"], body["caste_name"], bool(body.get("is_subcaste", False)))
                return self._send(200, inst)

            return self._send(404, {"detail": "Not found"})
        except ValueError as e:
            return self._send(400, {"detail": str(e)})
        except Exception as e:
            return self._send(500, {"detail": str(e)})

    def do_DELETE(self):
        path = urlparse(self.path).path
        try:
            m = re.fullmatch(r"/api/instances/([^/]+)", path)
            if m:
                ok = GAME_MANAGER.delete_instance(unquote(m.group(1)))
                return self._send(200 if ok else 404, {"ok": ok})

            m = re.fullmatch(r"/api/instances/([^/]+)/orders/([^/]+)/(\d+)", path)
            if m:
                inst = GAME_MANAGER.delete_stacked_order(unquote(m.group(1)), unquote(m.group(2)), int(m.group(3)))
                return self._send(200, inst)

            return self._send(404, {"detail": "Not found"})
        except ValueError as e:
            return self._send(400, {"detail": str(e)})
        except Exception as e:
            return self._send(500, {"detail": str(e)})


if __name__ == "__main__":
    port = int(os.environ.get("PYTHON_PORT", "8000"))
    t = threading.Thread(target=_tick_loop, daemon=True)
    t.start()
    server = ThreadingHTTPServer(("127.0.0.1", port), WotcHandler)
    print(f"WOTC:GC Python backend listening on http://127.0.0.1:{port}", flush=True)
    server.serve_forever()
