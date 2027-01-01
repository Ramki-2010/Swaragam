"""
The home beta from upload to answer with real recordings, and how often its three-note guard refuses real singing.

    python scripts/sandbox_beta_real_audio.py guard           windows of our 69 clips and the 25 new recordings (our own pitch tracker)
    python scripts/sandbox_beta_real_audio.py SA.m4a SONG.m4a starts the server, sends both files as the page does, prints what the page would get
"""
import json
import sys
import threading
import time
import urllib.request

import numpy as np

import beta_recognize as B
import sandbox_tonic_common as T


def guard():
    import sandbox_outside_ragas as O
    sets = O.known()
    for s in ("69", "25"):
        for sec in (30, 60):
            n, count, few, low = int(sec * 22050) // 512 + 1, 0, 0, []
            for q in sets[s]:
                f0, v, sa = q[3]
                for a in range(0, len(f0) - n + 1, n):
                    keep, c = T.gate_repaired(f0[a:a + n], sa, v[a:a + n])
                    g = c[keep]
                    count += 1
                    if len(g) < B.MIN_FRAMES or len(g) / max(int(v[a:a + n].sum()), 1) < B.MIN_GATING:
                        few += 1
                    else:
                        low.append(B.distinct_notes(g))
            print("%s clips, %d s windows: %d; too little steady singing %d; refused only for fewer than %d notes %d (%.0f%%); median %d notes" % (
                s, sec, count, few, B.MIN_NOTES, sum(x < B.MIN_NOTES for x in low), 100 * np.mean([x < B.MIN_NOTES for x in low]), np.median(low)))


def pipeline(sa_file, song):
    import beta_server as S
    app = S.App()
    srv = S.Server(("127.0.0.1", 0), S.handler(app))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d/" % srv.server_address[1]

    def run(url, path):
        with open(path, "rb") as fh:
            req = urllib.request.Request(base + url, data=fh.read(), headers={"Origin": base[:-1]})
        with urllib.request.urlopen(req, timeout=60) as r:
            job = json.load(r)["job"]
        while True:
            with urllib.request.urlopen(base + "jobs/" + job, timeout=60) as r:
                s = json.load(r)
            if s["state"] == "done":
                return s["result"]
            time.sleep(.5)
    try:
        m = run("sa", sa_file)
        print("held Sa:", json.dumps(m))
        if m["status"] == "measured":
            r = run("recognise?sa=%s" % m["sa_hz"], song)
            print("song:", json.dumps(r))
            same = B.recognise(song, m["sa_hz"])
            print("same answer without the server:", all(same.get(k) == r.get(k) for k in ("status", "raga", "margin", "kept_frames", "reason")))
    finally:
        srv.shutdown()
        app.close()


if __name__ == "__main__":
    if sys.argv[1:] == ["guard"]:
        guard()
    elif len(sys.argv) == 3:
        pipeline(*sys.argv[1:])
    else:
        raise SystemExit(__doc__)
