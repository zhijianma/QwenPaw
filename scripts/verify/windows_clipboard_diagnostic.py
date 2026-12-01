"""Trace a Windows clipboard bitmap through a released QwenPaw UI."""

import base64
import hashlib
import io
import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

import win32clipboard
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

from desktop_verify import SEL_INPUT, SEL_SEND_BTN, SEL_TOUR_NEXT, _http

out = Path("diagnostic-result")
out.mkdir(exist_ok=True)
surface = os.environ["SURFACE"]
base = os.environ["BASE_URL"]
marker = "QwenPaw clipboard diagnostic"
received = threading.Event()
report = {"surface": surface, "preview": [], "model_images": []}


def pixels(image):
    rgb = image.convert("RGB")
    return {"size": list(rgb.size),
            "rgb_sha256": hashlib.sha256(rgb.tobytes()).hexdigest()}


def record(key, value):
    report[key] = value
    print(key, value, flush=True)
    (out / "report.json").write_text(json.dumps(report, indent=2))


class Receiver(BaseHTTPRequestHandler):
    def do_POST(self):
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        for message in request.get("messages", []):
            content = message.get("content")
            if not isinstance(content, list):
                continue
            for part in content:
                if part.get("type") != "image_url":
                    continue
                url = part["image_url"]["url"]
                if url.startswith("data:"):
                    image = Image.open(io.BytesIO(base64.b64decode(url.split(",", 1)[1])))
                    report["model_images"].append(pixels(image))
                else:
                    report["model_images"].append({"scheme": urlsplit(url).scheme})
        received.set()
        reply = {"id": "chatcmpl-diag", "object": "chat.completion",
                 "created": int(time.time()), "model": "clipboard-model"}
        if request.get("stream"):
            reply["object"] += ".chunk"
            frames = []
            for delta, finish in [({"role": "assistant", "content": "Diagnostic received."}, None), ({}, "stop")]:
                reply["choices"] = [{"index": 0, "delta": delta, "finish_reason": finish}]
                frames.append("data: " + json.dumps(reply))
            body = ("\n\n".join(frames + ["data: [DONE]", ""])+ "\n").encode()
            mime = "text/event-stream"
        else:
            reply["choices"] = [{"index": 0, "message": {"role": "assistant", "content": "Diagnostic received."}, "finish_reason": "stop"}]
            body = json.dumps(reply).encode()
            mime = "application/json"
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Receiver)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    model = {"id": "clipboard-model", "name": "Clipboard model",
             "supports_image": True, "supports_multimodal": True}
    _http("POST", base + "/api/models/custom-providers",
          body={"id": "clipboard-diag", "name": "Clipboard diagnostic",
                "default_base_url": f"http://127.0.0.1:{server.server_port}/v1",
                "api_key": "local-diagnostic", "auto_discover": False, "models": [model]})
    _http("PUT", base + "/api/models/active", body={"provider_id": "clipboard-diag",
          "model": model["id"], "scope": "global"})
    image = Image.new("RGB", (442, 222), "#e1ecf8")
    draw = ImageDraw.Draw(image)
    draw.rectangle((25, 26, 210, 160), fill="#cd3b53")
    draw.text((40, 180), marker, fill="black")
    expected = pixels(image)
    record("clipboard_source", expected)
    bmp = io.BytesIO()
    image.save(bmp, "BMP")
    win32clipboard.OpenClipboard()
    try:
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardData(win32clipboard.CF_DIB, bmp.getvalue()[14:])
    finally:
        win32clipboard.CloseClipboard()
    with sync_playwright() as pw:
        if surface == "desktop":
            browser = pw.chromium.connect_over_cdp(os.environ["CDP_URL"])
            ctx = browser.contexts[0]
            page = ctx.pages[0]
        else:
            browser = pw.chromium.launch(channel="msedge", headless=False)
            ctx = browser.new_context()
            page = ctx.new_page()
            page.goto(base)
        try:
            session = ctx.new_cdp_session(page)
            session.send("Network.enable")
            session.send("Network.clearBrowserCache")
            session.send("Network.setCacheDisabled", {"cacheDisabled": True})
            page.reload()
            record("page_origin", page.url.split("?")[0])
            editor = page.locator(SEL_INPUT).first
            editor.wait_for(timeout=90000)
            for _ in range(10):
                nxt = page.locator(SEL_TOUR_NEXT).first
                if not nxt.is_visible():
                    break
                nxt.click()
                page.wait_for_timeout(200)
            page.on("response", lambda r: report["preview"].append(
                [urlsplit(r.url).path, r.status]) if "/files/preview/" in r.url else None)
            if os.getenv("NORMALIZE_UPLOAD_RESPONSE"):
                def normalize_response(route):
                    response = route.fetch()
                    data = response.json()
                    original = Path(data["url"])
                    record("actual_upload_path", str(original))
                    prefix = chr(92) * 2 + "?" + chr(92)
                    assert str(original).startswith(prefix)
                    plain = Path(str(original)[len(prefix):])
                    assert plain.is_absolute() and plain.samefile(original)
                    data["url"] = str(plain)
                    route.fulfill(response=response, json=data)

                page.route("**/api/console/upload", normalize_response)
            page.bring_to_front()
            editor.click()
            editor.fill(marker)
            with page.expect_response(lambda r: urlsplit(r.url).path.endswith("/console/upload"), timeout=30000) as upload:
                page.keyboard.press("Control+v")
            record("upload_http", upload.value.status)
            path = Path(upload.value.json()["url"])
            record("uploaded_path", str(path))
            record("on_disk", pixels(Image.open(path)))
            with page.expect_request(lambda r: r.method == "POST" and urlsplit(r.url).path.endswith("/console/chat"), timeout=30000) as send:
                page.locator(SEL_SEND_BTN).first.click()
            parts = send.value.post_data_json["input"][-1]["content"]
            record("sent_images", [p.get("image_url") for p in parts if p["type"] == "image"])
            until = time.monotonic() + 75
            while time.monotonic() < until and not report["model_images"]:
                page.wait_for_timeout(500)
            record("model_request_seen", received.is_set())
            record("provider_images", report["model_images"])
            rendered = page.locator("img").evaluate_all(
                "(imgs) => imgs.filter(i=>i.src.includes('/files/preview/')).map(i=>({width:i.naturalWidth,height:i.naturalHeight,visible:i.getBoundingClientRect().width>0}))")
            record("rendered", rendered)
            assert expected == report["on_disk"]
            assert any(Path(url) == path for url in report["sent_images"])
            assert any(i["visible"] and [i["width"], i["height"]] == expected["size"] for i in rendered)
            assert expected in report["model_images"]
        finally:
            page.screenshot(path=str(out / "surface.png"), timeout=8000)
            record("preview", report["preview"])


if __name__ == "__main__":
    main()
