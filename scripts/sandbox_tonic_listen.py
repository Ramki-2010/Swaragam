"""
Local page for setting Sa by ear (docs/research/TONIC/DRONE_METHOD.md, rules 4-6).

Plays each recording against an adjustable Sa drone.  The page never receives the raga,
the file name, or any computed Sa.  Items: every clip the drone method left unsettled
(each twice) plus three known clips as a consistency check, in a fixed shuffled order.
Runs on 127.0.0.1 only.  Answers: "Tonic results/listening/answers.json" (gitignored).

Usage: python scripts/sandbox_tonic_listen.py [--port 8765]      then open the address shown
       python scripts/sandbox_tonic_listen.py --score            after saving
"""
import argparse
import csv
import json
import os
import random
import subprocess
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import sandbox_tonic_common as T
from sandbox_tonic_drone import OUT as DRONE, SEED

HERE = os.path.join(T.RESULTS, "listening")
ANSWERS = os.path.join(HERE, "answers.json")
CONTROLS = 3

PAGE = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Set Sa by ear</title>
<style>
:root{color-scheme:light dark;--bg:#faf7f1;--card:#fff;--fg:#2a2320;--mute:#6d625b;--line:#ded5c8;--ac:#8c3b1f;--on:#fff}
@media(prefers-color-scheme:dark){:root{--bg:#1b1715;--card:#262019;--fg:#f0e8dd;--mute:#b0a497;--line:#443a31;--ac:#e08a5f;--on:#1b1715}}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,sans-serif}
main{max-width:640px;margin:0 auto;padding:24px 16px;display:grid;gap:20px}
h1{font-size:1.5rem;margin:0}p{margin:0;color:var(--mute)}
section{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;display:grid;gap:14px}
h2{font-size:1.05rem;margin:0}audio,input[type=range]{width:100%}input[type=range]{accent-color:var(--ac)}
.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
button{font:inherit;padding:8px 12px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--fg);cursor:pointer}
button.on{background:var(--ac);color:var(--on);border-color:var(--ac)}
output{font-variant-numeric:tabular-nums;font-weight:600}.saved{color:var(--ac);font-weight:600}
</style><main><h1>Set Sa by ear</h1>
<p>Play a recording, start the drone, and move the slider until the drone sits on Sa. The octave does not matter.
Some recordings are there to check consistency. Nothing here tells you which.</p><div id="list" style="display:grid;gap:16px"></div></main>
<script>
let ctx,osc=[],gain,playing=null;const hz=v=>100*Math.pow(2,v/1200);
function stop(){osc.forEach(o=>o.stop());osc=[];if(playing)playing.classList.remove('on');playing=null}
function tune(v){osc.forEach((o,i)=>o.frequency.setTargetAtTime(hz(v)*[1,2,4][i],ctx.currentTime,.02))}
function start(v,vol){ctx=ctx||new AudioContext();ctx.resume();gain=ctx.createGain();gain.gain.value=vol;gain.connect(ctx.destination);
 osc=[1,2,4].map((m,i)=>{const o=ctx.createOscillator(),g=ctx.createGain();o.type='triangle';o.frequency.value=hz(v)*m;g.gain.value=[.5,.35,.15][i];o.connect(g).connect(gain);o.start();return o})}
fetch('items').then(r=>r.json()).then(items=>items.forEach(it=>{
 const s=document.createElement('section');let conf=it.saved?it.saved.confidence:null;
 s.innerHTML=`<h2>Recording ${it.n}</h2><audio controls preload="none" src="audio/${it.n}"></audio>
 <label>Drone pitch <output></output><input class="p" type="range" min="0" max="1200" step="5"></label>
 <div class="row"><button class="d">Drone on/off</button><button data-s="-100">Semitone down</button><button data-s="-5">Fine down</button><button data-s="5">Fine up</button><button data-s="100">Semitone up</button></div>
 <label>Drone volume <input class="v" type="range" min="0" max="0.5" step="0.01" value="0.15"></label>
 <div class="row"><button class="c" data-c="confident">Confident</button><button class="c" data-c="unsure">Not sure</button><button class="save">Save</button><span class="saved" role="status"></span></div>`;
 const p=s.querySelector('.p'),o=s.querySelector('output'),v=s.querySelector('.v'),d=s.querySelector('.d'),m=s.querySelector('.saved');
 p.value=it.saved?it.saved.cents:it.start;const show=()=>{o.textContent=hz(+p.value).toFixed(1)+' Hz';if(playing===d)tune(+p.value)};show();p.oninput=show;
 v.oninput=()=>{if(playing===d)gain.gain.value=+v.value};
 d.onclick=()=>{const me=playing===d;stop();if(!me){start(+p.value,+v.value);playing=d;d.classList.add('on')}};
 s.querySelectorAll('[data-s]').forEach(b=>b.onclick=()=>{p.value=((+p.value+ +b.dataset.s)%1200+1200)%1200;show()});
 const cs=[...s.querySelectorAll('.c')],mark=()=>cs.forEach(b=>b.classList.toggle('on',b.dataset.c===conf));mark();cs.forEach(b=>b.onclick=()=>{conf=b.dataset.c;mark()});
 if(it.saved)m.textContent='Saved';
 s.querySelector('.save').onclick=async()=>{if(!conf){m.textContent='Choose Confident or Not sure first';return}
  try{const r=await fetch('save',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({n:it.n,cents:+p.value,confidence:conf})});m.textContent=r.ok?'Saved':'Not saved, try again'}catch(e){m.textContent='Not saved: the page has lost its server'}};
 document.getElementById('list').append(s)}));
</script></html>"""


def read(path, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def items():
    """Fixed order for a fixed seed; the key stays on the server."""
    with open(os.path.join(DRONE, "result_unknown.csv"), encoding="utf-8") as fh:
        todo = [r["clip"] for r in csv.DictReader(fh) if r["settled"] != "True"]
    clips = {c["clip"]: c for c in T.load_clips()}
    rng = random.Random(20261224)
    pool = sorted(c for c in clips if clips[c]["src"] == "varnam")
    order = todo * 2 + rng.sample(pool, CONTROLS)
    rng.shuffle(order)
    return [dict(n=i + 1, clip=c, path=os.path.join(SEED, clips[c]["seed_file"]),
                 start=rng.randrange(0, 1200, 5)) for i, c in enumerate(order)]


def make_audio(it):
    out = os.path.join(HERE, "%d.mp3" % it["n"])
    if not os.path.exists(out):
        subprocess.run(["ffmpeg", "-v", "error", "-i", it["path"], "-t", "120", "-ac", "1", "-b:a", "128k",
                        "-map_metadata", "-1", out], check=True)
    return out


def serve(port):
    os.makedirs(HERE, exist_ok=True)
    todo = items()
    audio = {it["n"]: make_audio(it) for it in todo}

    class H(BaseHTTPRequestHandler):
        def send(self, code, kind, body, extra=()):
            self.send_response(code)
            for k, v in (("Content-Type", kind), ("Content-Length", str(len(body))),
                         ("Cache-Control", "no-store"), *extra):
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/":
                return self.send(200, "text/html; charset=utf-8", PAGE.encode())
            if self.path == "/items":
                got = read(ANSWERS, {})
                return self.send(200, "application/json", json.dumps(
                    [dict(n=i["n"], start=i["start"], saved=got.get(str(i["n"]))) for i in todo]).encode())
            n = self.path.rsplit("/", 1)[-1]
            if self.path.startswith("/audio/") and n.isdigit() and int(n) in audio:
                with open(audio[int(n)], "rb") as fh:
                    b = fh.read()
                rng = self.headers.get("Range", "")
                if rng.startswith("bytes="):
                    lo, _, hi = rng[6:].partition("-")
                    if lo.isdigit() and int(lo) < len(b):
                        lo, hi = int(lo), min(int(hi), len(b) - 1) if hi.isdigit() else len(b) - 1
                        return self.send(206, "audio/mpeg", b[lo:hi + 1],
                                         [("Content-Range", "bytes %d-%d/%d" % (lo, hi, len(b)))])
                return self.send(200, "audio/mpeg", b, [("Accept-Ranges", "bytes")])
            self.send(404, "text/plain", b"not found")

        def do_POST(self):
            if self.path != "/save" or self.headers.get("Content-Type") != "application/json":
                return self.send(404, "text/plain", b"not found")
            try:
                d = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 1000)))
                n, c, conf = int(d["n"]), float(d["cents"]), d["confidence"]
                if n not in audio or not 0 <= c <= 1200 or conf not in ("confident", "unsure"):
                    raise ValueError
            except (ValueError, KeyError, TypeError):
                return self.send(400, "text/plain", b"bad answer")
            got = read(ANSWERS, {})
            got[str(n)] = dict(cents=c, hz=round(100 * 2 ** (c / 1200), 2), confidence=conf,
                               saved_at=time.strftime("%Y-%m-%dT%H:%M:%S"))
            with open(ANSWERS + ".tmp", "w", encoding="utf-8") as fh:
                json.dump(got, fh, indent=1)
            os.replace(ANSWERS + ".tmp", ANSWERS)
            self.send(200, "text/plain", b"saved")

        def log_message(self, *a):
            pass

    print("Open http://127.0.0.1:%d/  (%d recordings; Ctrl+C to stop)" % (port, len(todo)), flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()


def score():
    got = read(ANSWERS, {})
    ref = {c["clip"]: c["ref"] for c in T.add_outside_sa(T.load_clips())}
    with open(os.path.join(DRONE, "result_unknown.csv"), encoding="utf-8") as fh:
        drone = {r["clip"]: float(r["drone_sa"]) for r in csv.DictReader(fh)}
    import numpy as np
    for it in items():
        a = got.get(str(it["n"]))
        if not a:
            print("Recording %d: no answer yet" % it["n"])
            continue
        known = ref[it["clip"]]
        d = float(T.fold(1200 * np.log2(a["hz"] / (known or drone[it["clip"]]))))
        print("%-46s ear %.1f Hz (%s), %+.0f cents from the %s" % (
            it["clip"][:46], a["hz"], a["confidence"], d, "outside value" if known else "drone value"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--score", action="store_true")
    a = ap.parse_args()
    score() if a.score else serve(a.port)
