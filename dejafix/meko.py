"""A small Meko client: MCP tools over streamable HTTP, plus the Datapack REST API for uploads."""

import base64
import hashlib
import json
import os
import time
from pathlib import Path

import httpx

MCP_URL = os.environ.get("MEKO_MCP_URL", "https://mcp.mekodata.ai/mcp")
API_URL = os.environ.get("MEKO_API_URL", "https://api.mekodata.ai/api/v1")
UA = "dejafix/0.1"


class MekoError(RuntimeError):
    pass


class Meko:
    def __init__(self, api_key: str | None = None, datapack_id: str | None = None):
        self.key = api_key or os.environ["MEKO_API_KEY"]
        self.datapack_id = datapack_id
        self.http = httpx.Client(timeout=90)
        self._lock = __import__("threading").Lock()
        self.session = None
        self._id = 0
        self.calls: list[dict] = []  # every tool call, for the report

    # ---------- MCP ----------
    def _headers(self):
        h = {
            "Authorization": f"Bearer {self.key}",
            "User-Agent": UA,
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        }
        if self.session:
            h["mcp-session-id"] = self.session
        return h

    def _post(self, payload):
        with self._lock:
            return self._post_locked(payload)

    def _post_locked(self, payload):
        r = self.http.post(MCP_URL, headers=self._headers(), json=payload)
        if r.status_code >= 400:
            raise MekoError(f"MCP HTTP {r.status_code}: {r.text[:300]}")
        if "mcp-session-id" in r.headers:
            self.session = r.headers["mcp-session-id"]
        if not r.text.strip():
            return None
        if r.headers.get("content-type", "").startswith("text/event-stream"):
            msgs = [json.loads(l[5:]) for l in r.text.splitlines() if l.startswith("data:")]
            return msgs[-1] if msgs else None
        return r.json()

    def connect(self):
        self._id += 1
        self._post({"jsonrpc": "2.0", "id": self._id, "method": "initialize",
                    "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                               "clientInfo": {"name": "dejafix", "version": "0.1"}}})
        self._post({"jsonrpc": "2.0", "method": "notifications/initialized"})
        return self

    def tool(self, tool_name: str, **args):
        if self.session is None:
            self.connect()
        name = tool_name
        if self.datapack_id and "datapack_id" not in args and name not in ("datapack_create", "datapack_list"):
            args["datapack_id"] = self.datapack_id
        args = {k: (json.dumps(v) if k == "metadata" and isinstance(v, dict) else v)
                for k, v in args.items() if v is not None}
        t0 = time.time()
        for attempt in range(4):
            self._id += 1
            msg = self._post({"jsonrpc": "2.0", "id": self._id, "method": "tools/call",
                              "params": {"name": name, "arguments": args}})
            if msg and "error" in msg and "session" in json.dumps(msg["error"]).lower():
                self.session = None
                self.connect()
                continue
            break
        if msg is None or "error" in msg:
            raise MekoError(f"{name}: {msg and msg.get('error')}")
        res = msg["result"]
        if "structuredContent" in res and res["structuredContent"]:
            out = res["structuredContent"]
        else:
            text = "".join(c.get("text", "") for c in res.get("content", []) if c.get("type") == "text")
            try:
                out = json.loads(text)
            except ValueError:
                out = {"text": text}
        if res.get("isError"):
            raise MekoError(f"{name}: {json.dumps(out)[:400]}")
        self.calls.append({"tool": name, "ms": int((time.time() - t0) * 1000)})
        return out

    # ---------- REST: knowledge-base upload ----------
    def _api(self, method, path, **kw):
        h = {"Authorization": f"Bearer {self.key}", "User-Agent": UA}
        for _ in range(5):
            r = self.http.request(method, API_URL + path, headers=h, **kw)
            if r.status_code != 429:
                break
            time.sleep(int(r.headers.get("Retry-After", "60")) + 1)  # the key allows 60 requests a minute
        body = r.json() if r.text else {}
        if r.status_code >= 400:
            raise MekoError(f"{method} {path} {r.status_code}: {body}")
        return body.get("data", body)

    def create_datapack(self, name: str, description: str = "") -> str:
        d = self._api("POST", "/datapacks", json={"name": name, "description": description})
        self.datapack_id = d["datapack_id"]
        return self.datapack_id

    def upload_knowledge(self, path: Path, wait: bool = True) -> str:
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        d = self._api("POST", f"/datapacks/{self.datapack_id}/knowledge-bases/upload-url",
                      json={"filename": path.name, "size": len(data), "content_hash": digest,
                            "client": UA})
        if not d.get("already_uploaded"):
            r = self.http.post(d["url"], data=d["fields"], files={"file": (path.name, data)})
            if r.status_code >= 300:
                raise MekoError(f"storage upload {r.status_code}: {r.text[:300]}")
        status_url = d["status_url"]
        while wait:
            s = self.http.get(status_url, headers={"Authorization": f"Bearer {self.key}",
                                                   "User-Agent": UA})
            state = s.json().get("data", {}).get("state") if s.status_code == 200 else "pending"
            if state in ("completed", "failed", "abandoned", "oversized"):
                if state != "completed":
                    raise MekoError(f"{path.name}: {state}")
                break
            time.sleep(3)
        return digest

    def put_artifact(self, filename: str, content: bytes, content_type: str):
        return self._api("POST", f"/datapacks/{self.datapack_id}/artifacts",
                         json={"filename": filename, "content_type": content_type,
                               "content_base64": base64.b64encode(content).decode()})
