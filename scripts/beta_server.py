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
Requests must name this computer by address (or as localhost) and come from this page, so that other websites open in
the same browser cannot use the server.
"""
import argparse
import glob
import ipaddress
import json
import os
import secrets
import shutil
import socket
import subprocess
import tempfile
import threading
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
MAX_UPLOAD_SECONDS = 600             # for the whole upload; the handler's timeout is per read
# containers ffmpeg may open: no playlists or other formats that pull in further files or addresses
FFMPEG_FORMATS = "mov,aac,ogg,matroska,amr,caf,wav,mp3,flac"

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = {"/": (os.path.join(HERE, "beta_page.html"), "text/html; charset=utf-8"),     # the only files served
         "/banner.png": (os.path.join(HERE, os.pardir, "docs", "assets", "swaragam-banner.png"), "image/png")}


def looks_like_audio(path):
    """Only the usual recording formats reach the decoders; libsndfile also opens rare ones with known faults."""
    with open(path, "rb") as fh:
        h = fh.read(12)
    return (h[:4] == b"RIFF" and h[8:] == b"WAVE") or h[4:8] == b"ftyp" or h[:3] == b"ID3" \
        or h[:4] in (b"fLaC", b"OggS", b"caff", b"\x1aE\xdf\xa3") or h[:5] == b"#!AMR" \
        or (len(h) > 1 and h[0] == 0xFF and h[1] & 0xE0 == 0xE0)          # MP3 or AAC frames


def decode_if_needed(path):
    """soundfile formats go straight through; others become WAV at their own rate (librosa resamples)."""
    if not looks_like_audio(path):
        return None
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
    def __init__(self, models=None, port=0):
        self.models = models or B.load_models()     # missing models stop the server at start
        prefix = "swaragam_beta_%d_" % port
        if port:                                    # recordings left by a run that was killed; the port is ours by now
            for old in glob.glob(os.path.join(glob.escape(tempfile.gettempdir()), prefix + "*")):
                shutil.rmtree(old, ignore_errors=True)
        self.tmp = tempfile.mkdtemp(prefix=prefix)
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.jobs = OrderedDict()
        self.lock = threading.Lock()                # guards jobs and reserved
        self.reserved = 0                           # uploads still arriving

    def waiting(self):
        with self.lock:
            return self.reserved + sum(not f.done() for f in self.jobs.values())

    def reserve(self):
        """A place in the queue, taken before the upload is read.  False when full."""
        with self.lock:
            if self.reserved + sum(not f.done() for f in self.jobs.values()) >= MAX_JOBS_WAITING:
                return False
            self.reserved += 1
            return True

    def release(self):
        with self.lock:
            self.reserved -= 1

    def submit(self, path, sa):
        job = secrets.token_urlsafe(9)
        future = self.pool.submit(self.work, path, sa)
        future.add_done_callback(self.report)
        with self.lock:
            self.jobs[job] = future
            while len(self.jobs) > JOBS_KEPT and next(iter(self.jobs.values())).done():
                self.jobs.popitem(last=False)
        return job

    def job(self, name):
        with self.lock:
            return self.jobs.get(name)

    @staticmethod
    def report(future):
        """Failures reach the console; the client only hears that there was one."""
        if not future.cancelled() and future.exception():
            print("analysis failed: %r" % future.exception(), flush=True)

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
        self.pool.shutdown(cancel_futures=True)     # waits for the running analysis only
        shutil.rmtree(self.tmp, ignore_errors=True)


def local_request(host, origin):
    """True if Host is an address or localhost, and Origin (when sent) is this same server.  A website that points its
    own name at this computer, or posts here from its page, fails one of the two."""
    try:
        name = urlsplit("//" + host).hostname or ""
        if name != "localhost":
            ipaddress.ip_address(name)
    except ValueError:
        return False
    return origin is None or origin == "http://" + host


class Server(ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"

    def server_bind(self):
        if os.name == "nt":                         # otherwise a second server, e.g. with --lan, could share the port
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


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

        def foreign(self):
            return not local_request(self.headers.get("Host", ""), self.headers.get("Origin"))

        def do_GET(self):
            if self.foreign():
                return self.send(403, dict(error="open this page by its address"))
            path = urlsplit(self.path).path
            if path in FILES:
                with open(FILES[path][0], "rb") as fh:
                    return self.send(200, fh.read(), FILES[path][1])
            if path == "/health":
                return self.send(200, dict(ok=True, model_version=B.FEATURE_VERSION_V140, waiting=app.waiting()))
            f = app.job(path[6:]) if path.startswith("/jobs/") else None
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
            if self.foreign():
                return self.refuse(403, "open this page by its address", n)
            if not 0 < n <= MAX_BYTES:
                return self.refuse(413, "recording empty or too large", n)
            sa = None
            if u.path == "/recognise":
                try:
                    sa = B.sa_to_hz(parse_qs(u.query).get("sa", [""])[0].strip())
                except ValueError:
                    return self.refuse(400, "sa must be a note name or 50-1000 Hz", n)
            if not app.reserve():
                return self.refuse(503, "busy, try again in a minute", n)
            try:
                self.receive(n, sa)
            finally:
                app.release()

        def receive(self, n, sa):
            fd, path = tempfile.mkstemp(dir=app.tmp)
            left, submitted, late = n, False, time.monotonic() + MAX_UPLOAD_SECONDS
            try:
                with os.fdopen(fd, "wb") as fh:
                    while left:
                        chunk = self.rfile.read1(min(left, 1 << 20))     # what has arrived, so the limit below is reached
                        if not chunk:
                            break
                        fh.write(chunk)
                        left -= len(chunk)
                        if left and time.monotonic() > late:
                            break
                if left:
                    self.close_connection = True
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
    server = Server(("0.0.0.0" if a.lan else "127.0.0.1", a.port), None)       # the port first: App clears this port's old files
    app = App(port=a.port)
    server.RequestHandlerClass = handler(app)
    if not shutil.which("ffmpeg"):
        print("ffmpeg not found: phone formats such as m4a will not work, WAV, FLAC, OGG and MP3 will", flush=True)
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
