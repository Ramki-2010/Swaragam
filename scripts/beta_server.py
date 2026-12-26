"""
Home-beta server around beta_recognize.py.  Standard library only; home testing, not for the internet.

    python scripts/beta_server.py          this computer only, http://127.0.0.1:8790/
    python scripts/beta_server.py --lan    also other devices on the home Wi-Fi (no password, plain HTTP)

GET  /                 test page                      GET /health
POST /sa               body = audio of a held Sa      -> {"job": id}
POST /recognise?sa=X   body = audio of the song       -> {"job": id}     (X: Hz or note name)
GET  /jobs/<id>        {"state": "working"} or {"state": "done", "result": {...}} or {"state": "error"}

Audio is the raw request body.  It is written to a temporary folder, analysed and deleted; nothing is
saved (saving takes needs consent and is a later step).  One analysis runs at a time.
"""
import argparse
import json
import os
import secrets
import shutil
import socket
import subprocess
import tempfile
import time
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

import soundfile

import beta_recognize as B

PORT = 8790
MAX_BYTES = 80 * 1024 * 1024        # 360 s of 44.1 kHz stereo WAV is about 64 MB
MAX_BYTES_DRAINED = MAX_BYTES        # how much of a refused upload is read before answering (twice this)
MAX_JOBS_WAITING, JOBS_KEPT = 4, 50
# containers ffmpeg may open: no playlists or other formats that pull in further files or addresses
FFMPEG_FORMATS = "mov,aac,ogg,matroska,amr,caf,wav,mp3,flac"

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = {"/": (os.path.join(HERE, "beta_page.html"), "text/html; charset=utf-8"),     # the only files served
         "/banner.png": (os.path.join(HERE, os.pardir, "docs", "assets", "swaragam-banner.png"), "image/png")}


def decode_if_needed(path):
    """soundfile formats go straight through; others become WAV at their own rate (librosa resamples)."""
    try:
        soundfile.info(path)
        return path
    except Exception:
        out = path + ".wav"
        ok = subprocess.run(
            [shutil.which("ffmpeg") or "ffmpeg", "-v", "error", "-nostdin", "-protocol_whitelist", "file",
             "-format_whitelist", FFMPEG_FORMATS, "-i", path, "-vn", "-t", str(B.MAX_DURATION_SEC),
             "-c:a", "pcm_s16le", out], capture_output=True, timeout=300).returncode == 0
        return out if ok else None


class App:
    def __init__(self, models=None):
        self.models = models or B.load_models()     # missing models stop the server at start
        self.tmp = tempfile.mkdtemp(prefix="swaragam_beta_")
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.jobs = OrderedDict()

    def waiting(self):
        return sum(not f.done() for f in self.jobs.values())

    def submit(self, path, sa):
        job = secrets.token_urlsafe(9)
        self.jobs[job] = self.pool.submit(self.work, path, sa)
        while len(self.jobs) > JOBS_KEPT and next(iter(self.jobs.values())).done():
            self.jobs.popitem(last=False)
        return job

    def work(self, path, sa):
        t = time.time()
        usable = None
        try:
            usable = decode_if_needed(path)
            if usable is None:
                return dict(status="couldnt_process", reason="not a readable audio file")
            res = B.measure_sa(usable) if sa is None else B.recognise(usable, sa, self.models)
            if res["status"] != "couldnt_process":
                i = soundfile.info(usable)
                res["seconds_analysed"] = round(min(
                    i.duration, B.SA_SECONDS if sa is None else B.MAX_DURATION_SEC), 1)
            elif res["reason"].split(":")[0].endswith(("Error", "Exception")):
                res["reason"] = "not a readable audio file"     # no internal paths to the client
            res["seconds_taken"] = round(time.time() - t, 1)
            return res
        finally:
            for p in (path, path + ".wav"):      # also a partial conversion
                if os.path.exists(p):
                    os.remove(p)

    def close(self):
        self.pool.shutdown()
        shutil.rmtree(self.tmp, ignore_errors=True)


def handler(app):
    class H(BaseHTTPRequestHandler):
        timeout = 60

        def send(self, code, body, kind="application/json"):
            body = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(code)
            for k, v in (("Content-Type", kind), ("Content-Length", str(len(body))),
                         ("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff")):
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def refuse(self, code, why, length):
            """Read the unwanted body first: closing on unread data can reset the connection, so the
            sender never sees the reason."""
            left = min(max(length, 0), 2 * MAX_BYTES_DRAINED)
            try:
                while left:
                    chunk = self.rfile.read(min(left, 1 << 20))
                    if not chunk:
                        break
                    left -= len(chunk)
                self.close_connection = True
                self.send(code, dict(error=why))
            except OSError:
                self.close_connection = True

        def do_GET(self):
            path = urlsplit(self.path).path
            if path in FILES:
                with open(FILES[path][0], "rb") as fh:
                    return self.send(200, fh.read(), FILES[path][1])
            if path == "/health":
                return self.send(200, dict(ok=True, model_version=B.FEATURE_VERSION_V140, waiting=app.waiting()))
            f = app.jobs.get(path[6:]) if path.startswith("/jobs/") else None
            if f is None:
                return self.send(404, dict(error="not found"))
            if not f.done():
                return self.send(200, dict(state="working"))
            if f.exception():
                return self.send(500, dict(state="error", error="the server failed on this recording"))
            self.send(200, dict(state="done", result=f.result()))

        def do_POST(self):
            u = urlsplit(self.path)
            if u.path not in ("/sa", "/recognise"):
                return self.send(404, dict(error="not found"))
            try:
                n = int(self.headers.get("Content-Length", ""))
            except ValueError:
                return self.send(411, dict(error="Content-Length needed"))
            if not 0 < n <= MAX_BYTES:
                return self.refuse(413, "recording empty or too large", n)
            sa = None
            if u.path == "/recognise":
                try:
                    sa = B.sa_to_hz(parse_qs(u.query).get("sa", [""])[0].strip())
                except ValueError:
                    return self.refuse(400, "sa must be a note name or 50-1000 Hz", n)
            if app.waiting() >= MAX_JOBS_WAITING:
                return self.refuse(503, "busy, try again in a minute", n)
            fd, path = tempfile.mkstemp(dir=app.tmp)
            left, submitted = n, False
            try:
                with os.fdopen(fd, "wb") as fh:
                    while left:
                        chunk = self.rfile.read(min(left, 1 << 20))
                        if not chunk:
                            break
                        fh.write(chunk)
                        left -= len(chunk)
                if left:
                    return self.send(400, dict(error="upload was cut off"))
                job = app.submit(path, sa)
                submitted = True
            except OSError:                        # reset or timed out: nothing to answer
                self.close_connection = True
                return
            finally:
                if not submitted:                  # the file is closed by now (Windows needs that)
                    os.remove(path)
            self.send(202, dict(job=job))

        def log_message(self, *a):
            pass

    return H


def lan_address():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))        # no packet is sent
        return s.getsockname()[0]
    except OSError:
        return "this computer's address"
    finally:
        s.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=PORT)
    ap.add_argument("--lan", action="store_true", help="allow other devices on the home network")
    a = ap.parse_args()
    app = App()
    server = ThreadingHTTPServer(("0.0.0.0" if a.lan else "127.0.0.1", a.port), handler(app))
    print("Swaragam beta server: http://%s:%d/  (Ctrl+C to stop)" % (
        lan_address() if a.lan else "127.0.0.1", a.port), flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        app.close()


if __name__ == "__main__":
    main()
