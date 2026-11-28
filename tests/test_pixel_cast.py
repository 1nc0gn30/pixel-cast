"""Automated Test Suite for PixelCast Sovereign Bridge (`pixel-cast`)."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from pixel_cast.core import PixelCastManager, PixelDevice, StreamOptions
from pixel_cast.server import KEYMAP, app


client = TestClient(app, base_url="http://127.0.0.1:8080")


def test_pixel_device_dataclass():
    dev = PixelDevice(
        name="pixel-9-pro",
        tailscale_ip="100.64.0.10",
        os_name="android",
        online=True,
        ping_ms=4.2,
        adb_connected=True,
        adb_serial="100.64.0.10:5555",
        battery_level=94,
        battery_charging=True,
    )
    assert dev.name == "pixel-9-pro"
    assert dev.tailscale_ip == "100.64.0.10"
    assert dev.online is True
    assert dev.battery_level == 94


def test_stream_options_defaults():
    opts = StreamOptions()
    assert opts.bitrate == "8M"
    assert opts.max_size == 1080
    assert opts.max_fps == 60
    assert opts.audio is True
    assert opts.stay_awake is True


def test_manager_initialization_and_status():
    mgr = PixelCastManager()
    assert mgr.known_pixel_ip == "100.64.0.10"
    stream_st = mgr.get_stream_status()
    assert "active" in stream_st
    assert "uptime_seconds" in stream_st


def test_manager_tailscale_status_schema():
    mgr = PixelCastManager()
    ts = mgr.get_tailscale_status()
    assert "self" in ts
    assert "peers" in ts
    assert isinstance(ts["peers"], list)


def test_manager_adb_devices_list():
    mgr = PixelCastManager()
    devices = mgr.get_adb_devices()
    assert isinstance(devices, list)


def test_api_health_endpoint():
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["service"] == "pixel-cast"
    assert "adb_installed" in data


def test_api_system_status_endpoint():
    res = client.get("/api/status")
    assert res.status_code == 200
    data = res.json()
    assert "tailscale" in data
    assert "adb" in data
    assert "stream" in data


def test_api_set_target_endpoint():
    res = client.post("/api/target", json={"ip": "100.64.0.10"})
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["target_ip"] == "100.64.0.10"


def test_api_stream_status_endpoint():
    res = client.get("/api/stream/status")
    assert res.status_code == 200
    data = res.json()
    assert "active" in data


def test_keymap_navigation_constants():
    assert KEYMAP["home"] == 3
    assert KEYMAP["back"] == 4
    assert KEYMAP["power"] == 26
    assert KEYMAP["recents"] == 187
    assert KEYMAP["volup"] == 24
    assert KEYMAP["voldown"] == 25


def test_cli_help_exits_zero():
    res = subprocess.run(
        [sys.executable, str(ROOT_DIR / "bin" / "pixel-cast"), "--help"],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert res.returncode == 0
    for token in ("PixelCast", "status", "connect", "pair", "stream", "serve"):
        assert token in res.stdout


def test_server_runner_help_exits_zero():
    res = subprocess.run(
        [sys.executable, str(ROOT_DIR / "server.py"), "--help"],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert res.returncode == 0
    assert "--host" in res.stdout
    assert "--port" in res.stdout


def test_guardrail_robots_txt():
    robots = (ROOT_DIR / "public" / "robots.txt").read_text(encoding="utf-8")
    for agent in ("*", "Googlebot", "GPTBot", "ClaudeBot", "PerplexityBot", "Applebot"):
        assert f"User-agent: {agent}" in robots
    assert "Crawl-delay: 0" in robots
    assert "Sitemap: https://" in robots


def test_guardrail_sitemap_xml():
    sitemap_text = (ROOT_DIR / "public" / "sitemap.xml").read_text(encoding="utf-8")
    root = ET.fromstring(sitemap_text)
    assert root.tag.endswith("urlset")
    locs = [el.text for el in root.iter() if el.tag.endswith("loc") and el.text]
    lastmods = [el.text for el in root.iter() if el.tag.endswith("lastmod") and el.text]
    assert len(locs) >= 1
    assert len(lastmods) >= 1


def test_guardrail_netlify_toml():
    netlify = (ROOT_DIR / "netlify.toml").read_text(encoding="utf-8")
    assert 'publish = "public"' in netlify
    assert 'X-Frame-Options = "SAMEORIGIN"' in netlify
    assert 'X-Content-Type-Options = "nosniff"' in netlify
    assert 'Referrer-Policy = "strict-origin-when-cross-origin"' in netlify
    assert 'from = "/*"' in netlify
    assert 'to = "/index.html"' in netlify
    assert "status = 200" in netlify


def test_guardrail_index_html_json_ld_and_support():
    html = (ROOT_DIR / "public" / "index.html").read_text(encoding="utf-8")
    assert 'name="viewport"' in html
    assert 'property="og:title"' in html
    assert 'property="og:image"' in html
    assert 'name="twitter:card"' in html

    m = re.search(r'<script\s+type="application/ld\+json">([\s\S]*?)</script>', html, re.I)
    assert m is not None, "Missing JSON-LD script block"
    doc = json.loads(m.group(1))
    assert doc.get("@context") == "https://schema.org"
    graph = doc.get("@graph")
    assert isinstance(graph, list) and len(graph) >= 2

    app_node = next((n for n in graph if n.get("@type") in ("WebApplication", "SoftwareApplication")), None)
    faq_node = next((n for n in graph if n.get("@type") == "FAQPage"), None)
    assert app_node is not None
    assert "offers" in app_node
    assert "creator" in app_node
    assert faq_node is not None
    assert len(faq_node.get("mainEntity", [])) >= 2

    assert "https://buy.stripe.com/3cIfZg27PdKo2D64Ocfw40X" in html
    assert "GG2eQbVh8ut1BK6j1A2tz7pSySdLpD38BgyEhGcxdXoK" in html

    lower = html.lower()
    for forbidden in ("depay", "founding lifetime", "free citizen tier", "filter: blur"):
        assert forbidden not in lower, f"Forbidden stub found: {forbidden}"


def _spoofed_client(host_header):
    from fastapi.testclient import TestClient as _TC
    from pixel_cast.server import app as _app
    return _TC(_app, base_url="http://127.0.0.1:8080", headers={"host": host_header})


def test_evil_host_rejected():
    evil = _spoofed_client("evil.example.invalid")
    assert evil.get("/health").status_code == 403
    assert evil.post("/api/target", json={"ip": "100.64.0.10"}).status_code == 403


def test_trusted_origin_echoed_not_wildcard():
    res = client.options("/api/target", headers={"Origin": "http://127.0.0.1:3000"})
    assert res.status_code in (200, 204)
    assert res.headers.get("access-control-allow-origin") == "http://127.0.0.1:3000"
    res = client.options("/api/target", headers={"Origin": "https://evil.example.invalid"})
    assert "evil.example.invalid" not in res.headers.get("access-control-allow-origin", "")


def test_evil_origin_post_rejected():
    res = client.post("/api/target", json={"ip": "100.64.0.10"}, headers={"Origin": "https://evil.example.invalid"})
    assert res.status_code == 403


def test_security_headers_and_banner():
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.headers.get("x-content-type-options") == "nosniff"
    assert "strict-origin" in res.headers.get("referrer-policy", "")
    csp = res.headers.get("content-security-policy", "")
    assert "frame-ancestors" in csp and "http://127.0.0.1:3000" in csp
    assert "Python" not in res.headers.get("server", "")


def test_upload_traversal_sanitized(tmp_path):
    res = client.post(
        "/api/upload",
        files={"file": ("../../evil.sh", b"#!/bin/sh\necho pwned\n", "text/x-sh")},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["filename"] == "evil.sh"
    assert ".." not in data["local_path"]
    assert (tmp_path is not None) and data["local_path"].startswith("/home/zoth/NullAITech/pixel-cast/uploads/")


def test_upload_cap_enforced():
    big = b"x" * (51 * 1024 * 1024)
    res = client.post("/api/upload", files={"file": ("big.bin", big, "application/octet-stream")})
    assert res.status_code == 413
