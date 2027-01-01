"""
Checks for the held-Sa measurement and the home-beta server.  Uses synthetic tones and one seed clip
(a training clip, so its answer is not accuracy).  Writes nothing outside a temporary folder.
"""
import json
import os
import socket
import struct
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.request

import numpy as np
import soundfile

import beta_recognize as B
import beta_server as S
import sandbox_tonic_common as T
from beta_build_models import load_v140
from build_dataset_v140 import OUT_FEAT

SEED = os.path.join(T.ROOT, "datasets", "seed_carnatic")
work = tempfile.mkdtemp(prefix="swaragam_check_")


def check(ok, what):
    if not ok:
        raise SystemExit("STOP: " + what)
    print("ok  ", what)


def tone(name, freq, secs=4, sr=44100):
    f = np.broadcast_to(freq, int(secs * sr))
    ph = 2 * np.pi * np.cumsum(f) / sr
    y = sum(a * np.sin(k * ph) for k, a in ((1, .5), (2, .25), (3, .12)))
    p = os.path.join(work, name)
    soundfile.write(p, y * .6, sr)
    return p


def main():
    errors = []
    for hz in (103.7, 138.1, 157.9, 207.3, 233.9, 311.6):
        m = B.measure_sa(tone("t.wav", hz))
        errors.append(abs(1200 * np.log2(m["sa_hz"] / hz)) if m["status"] == "measured" else 9999)
    check(max(errors) < 3, "held tones measured, worst error %.2f cents" % max(errors))
    silence = tone("silence.wav", 0.0)
    check(B.measure_sa(silence)["status"] == "couldnt_process", "silence refused")
    glide = tone("glide.wav", 130 * 2 ** np.linspace(0, 1, 4 * 44100))
    check(B.measure_sa(glide)["status"] == "couldnt_process", "one-octave glide refused")

    data = load_v140()
    row = next(r for r, _ in data if r["raga_label"] == "Mohanam")
    sa = float(np.load(os.path.join(OUT_FEAT, row["feature_file"]))["sa_hz"])
    seed = os.path.join(SEED, row["seed_file"])
    direct = B.recognise(seed, sa)

    app = S.App()
    srv = S.Server(("127.0.0.1", 0), S.handler(app))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % srv.server_address[1]

    def call(path, body=None, **headers):
        try:
            with urllib.request.urlopen(urllib.request.Request(base + path, data=body, headers=headers), timeout=60) as r:
                raw = r.read()
                return r.status, json.loads(raw) if r.headers["Content-Type"] == "application/json" else raw
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def read(p):
        with open(p, "rb") as fh:
            return fh.read()

    def result(job):
        while True:
            code, s = call("/jobs/" + job)
            if s.get("state") != "working":
                return s.get("result", s)
            time.sleep(1)

    def post(path, body):
        code, j = call(path, body)
        check(code == 202, "accepted " + path.split("=")[0])
        return result(j["job"])

    check(call("/")[0] == 200 and call("/health")[1]["ok"], "page and health")
    keys = ("status", "raga", "ranking", "margin", "tier", "sa_hz", "kept_frames")
    res = post("/recognise?sa=%r" % sa, read(seed))
    check(json.loads(json.dumps({k: direct[k] for k in keys})) == {k: res[k] for k in keys},
          "server answer equals beta_recognize.py (%.0f s of audio took %.0f s)"
          % (res["seconds_analysed"], res["seconds_taken"]))
    m4a = os.path.join(work, "clip.m4a")
    subprocess.run(["ffmpeg", "-v", "error", "-i", seed, "-b:a", "128k", m4a], check=True)
    res2 = post("/recognise?sa=%r" % sa, read(m4a))
    check(res2["status"] in ("named", "cant_tell") and res2["ranking"][0][0] == res["ranking"][0][0],
          "m4a copy read; same raga first (%s), margin %.4f against %.4f" % (
              res2["ranking"][0][0], res2["margin"], res["margin"]))
    res = post("/sa", read(tone("sa.wav", 157.9)))
    check(res["status"] == "measured" and res["note"] == "D#", "/sa measures a held tone")
    check(post("/recognise?sa=D%23", read(silence))["status"] == "couldnt_process", "silent song")
    check("steady notes" in post("/recognise?sa=D%23", read(tone("held.wav", 233.9, 12)))["reason"], "one held note is not named")
    check(post("/sa", b"this is not audio" * 100)["status"] == "couldnt_process", "not audio")
    mat = b"\0\0\0\0\1\0\0\0\1\0\0\0" + bytes(4000)
    check(post("/sa", mat)["status"] == "couldnt_process", "rare sound formats refused")
    lst = b"#EXTM3U\n#EXTINF:1,\n" + seed.encode() + b"\n"
    check(post("/sa", lst)["status"] == "couldnt_process", "playlist pointing at a local file refused")
    check(call("/recognise?sa=H", b"x")[0] == 400, "bad Sa is 400")
    check(call("/jobs/nothing")[0] == 404, "unknown job is 404")
    S.MAX_BYTES, keep = 10, S.MAX_BYTES
    check(call("/sa", b"x" * 1000)[0] == 413, "oversized upload is 413")
    S.MAX_BYTES = keep
    a = call("/sa", read(tone("a.wav", 138.1)))[1]["job"]
    b = call("/sa", read(tone("b.wav", 207.3)))[1]["job"]
    check([result(a)["note"], result(b)["note"]] == ["C#", "G#"], "two jobs kept apart")
    def emptied():
        for _ in range(50):
            if not os.listdir(app.tmp):
                return True
            time.sleep(.1)
        return False

    def partial_upload(reset):
        c = socket.create_connection(srv.server_address)
        c.sendall(b"POST /sa HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Length: 5000000\r\n\r\n" + b"x" * 1000)
        time.sleep(.5)
        arrived = bool(os.listdir(app.tmp))
        if reset:                                   # linger 0: close sends a reset
            c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("HH", 1, 0))
            c.close()
        check(arrived and emptied(), "upload %s: file removed" % ("reset" if reset else "stalled"))
        c.close()

    check(call("/health", Host="evil.example:8790")[0] == 403 and call("/sa", b"x", Host="evil.example")[0] == 403,
          "another name for this computer refused")
    check(call("/sa", b"x", Origin="http://evil.example")[0] == 403 and call("/sa", b"x", Origin="null")[0] == 403,
          "another website's page refused")
    check(call("/health", Origin=base)[0] == 200, "own page accepted")
    held = [app.reserve() for _ in range(S.MAX_JOBS_WAITING + 1)]
    check(held == [True] * S.MAX_JOBS_WAITING + [False] and call("/sa", b"x")[0] == 503, "uploads still arriving count as waiting")
    for _ in range(S.MAX_JOBS_WAITING):
        app.release()
    try:
        S.Server(("0.0.0.0", srv.server_address[1]), None).server_close()
        second = True
    except OSError:
        second = False
    check(not second, "a second server on the same port refused")
    S.MAX_UPLOAD_SECONDS, keep = 1, S.MAX_UPLOAD_SECONDS
    c = socket.create_connection(srv.server_address)
    c.sendall(b"POST /sa HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Length: 5000000\r\n\r\n")
    c.settimeout(.2)
    answer = b""
    for _ in range(50):                             # a trickle: always some data, never finished
        try:
            c.sendall(b"x")
            answer = c.recv(100)
            break
        except TimeoutError:
            pass
    check(answer.startswith(b"HTTP/1.0 400") and emptied(), "upload past its time limit stopped, file removed")
    c.close()
    S.MAX_UPLOAD_SECONDS = keep
    for _ in range(50):
        if not app.waiting():
            break
        time.sleep(.1)
    check(app.waiting() == 0, "every place in the queue given back")

    partial_upload(reset=True)
    srv.RequestHandlerClass.timeout = 2
    partial_upload(reset=False)

    real = S.subprocess.run

    def broken(cmd, **kw):                          # ffmpeg leaves a partial file, then fails
        with open(cmd[-1], "wb") as fh:
            fh.write(b"partial")
        raise subprocess.TimeoutExpired(cmd, 1)

    S.subprocess.run = broken
    res = post("/sa", b"ID3not audio" * 100)
    S.subprocess.run = real
    check(res.get("state") == "error" and emptied(), "failed conversion: error reported, files removed")
    check(emptied() and app.waiting() == 0, "no uploaded audio or queue place left behind")
    srv.shutdown()
    app.close()


if __name__ == "__main__":
    main()
