"""
Local page for setting Sa by ear (docs/research/TONIC/DRONE_METHOD.md, rules 4-6).

Plays each recording; the researcher sings its Sa (microphone or phone recording) and the page
measures the sung pitch, then plays it back under the recording as a check.  A slider remains as
a fallback.  The voice is measured in the browser and never stored or sent.  The page never receives the raga,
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
.big{font-weight:600}[hidden]{display:none!important}summary{cursor:pointer;color:var(--mute)}details>*+*{margin-top:10px}
button:focus-visible,summary:focus-visible{outline:2px solid var(--ac);outline-offset:2px}button:disabled{opacity:.5;cursor:default}
</style><main><h1>Sing the Sa of each recording</h1>
<p>1. Play the recording until you can feel its Sa. 2. Press Record and sing "Sa", one long steady note. Any octave is fine.
3. Press Check: your note plays under the recording. Choose It sits right or Not sure, and it saves by itself. To change it, sing again.</p>
<p>Your voice is measured on this computer and not kept. Some recordings are there to check consistency.</p>
<p class="saved" id="count" role="status"></p>
<div id="list" style="display:grid;gap:16px"></div></main>
<script>
const done=new Set(),total=n=>document.getElementById('count').textContent=done.size===n?'All '+n+' saved. You are finished.':done.size+' of '+n+' saved';
let ctx,osc=[],gain,playing=null,busy=false;const hz=v=>100*Math.pow(2,v/1200),SECS=6;
const ac=()=>{ctx=ctx||new AudioContext();ctx.resume();return ctx};
function stop(){osc.forEach(o=>o.stop());osc=[];if(playing)playing.classList.remove('on');playing=null}
function quiet(){stop();document.querySelectorAll('audio').forEach(a=>a.pause())}
function tune(v){osc.forEach((o,i)=>o.frequency.setTargetAtTime(hz(v)*[1,2,4][i],ctx.currentTime,.02))}
function start(v,vol){ac();gain=ctx.createGain();gain.gain.value=vol;gain.connect(ctx.destination);
 osc=[1,2,4].map((m,i)=>{const o=ctx.createOscillator(),g=ctx.createGain();o.type='triangle';o.frequency.value=hz(v)*m;g.gain.value=[.5,.35,.15][i];o.connect(g).connect(gain);o.start();return o})}
// Pitch of one frame (YIN: first dip of the normalised difference below 0.15), 70-700 Hz, or 0.
function pitch(x,sr){const W=Math.floor(sr*.03),lo=Math.floor(sr/700),hi=Math.floor(sr/70),d=new Float32Array(hi+2);let sum=0;
 for(let t=1;t<=hi+1;t++){let e=0;for(let i=0;i<W;i++){const q=x[i]-x[i+t];e+=q*q}sum+=e;d[t]=sum?e*t/sum:1}
 for(let t=lo;t<=hi;t++)if(d[t]<.15){while(t<hi&&d[t+1]<d[t])t++;const a=d[t-1],b=d[t],c=d[t+1],k=a-2*b+c;return sr/(t+(k?(a-c)/(2*k):0))}
 return 0}
// Sung note as cents above 100 Hz within one octave, and the share of voiced frames within 40 cents of it.
function analyse(x,sr){const N=Math.floor(sr*.03)+Math.floor(sr/70)+2,step=Math.floor(sr*.03),c=[];
 for(let i=0;i+N<x.length;i+=step){const f=x.subarray(i,i+N);let e=0;for(const v of f)e+=v*v;if(Math.sqrt(e/N)<.004)continue;
  const h=pitch(f,sr);if(h)c.push(((1200*Math.log2(h/100))%1200+1200)%1200)}
 if(c.length<33)return{error:'I could not hear a clear note. Sing closer to the microphone, for at least 2 seconds.'};
 const gap=(a,b)=>((a-b+1800)%1200+1200)%1200-600;let best=0,n=-1;
 for(const m of c){const k=c.filter(v=>Math.abs(gap(v,m))<=40).length;if(k>n){n=k;best=m}}
 const near=c.map(v=>gap(v,best)).filter(v=>Math.abs(v)<=40).sort((a,b)=>a-b);
 const cents=((best+near[near.length>>1])%1200+1200)%1200,steady=n/c.length;
 return steady<.6?{error:'The note moved too much. Hold one steady Sa, without gamakam.'}:{cents,steady,frames:c.length}}
const mono=b=>{const o=new Float32Array(b.length);for(let k=0;k<b.numberOfChannels;k++){const y=b.getChannelData(k);for(let i=0;i<o.length;i++)o[i]+=y[i]/b.numberOfChannels}return o};
async function record(tick){const st=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:false,noiseSuppression:false,autoGainControl:false}});
 try{const r=new MediaRecorder(st),parts=[];r.ondataavailable=e=>parts.push(e.data);const end=new Promise(k=>r.onstop=k);r.start();
  for(let i=SECS;i>0;i--){tick(i);await new Promise(k=>setTimeout(k,1000))}r.stop();await end;return await new Blob(parts,{type:r.mimeType}).arrayBuffer()}
 finally{st.getTracks().forEach(t=>t.stop())}}
fetch('items').then(r=>r.json()).then(items=>items.forEach(it=>{
 const s=document.createElement('section');let conf=it.saved?it.saved.confidence:null,how=it.saved?it.saved.method||'slider':null,extra={};
 s.innerHTML=`<h2>Recording ${it.n}</h2><audio controls preload="none" src="audio/${it.n}"></audio>
 <div class="row"><button class="rec big">Record my Sa</button><button class="up">Use a phone recording</button><input class="file" type="file" accept="audio/*,video/mp4" hidden><button class="chk" disabled>Check with recording</button></div>
 <span class="msg" role="status"></span>
 <div class="row"><button class="c" data-c="confident">It sits right</button><button class="c" data-c="unsure">Not sure</button><span class="saved" role="status"></span></div>
 <details><summary>Adjust by hand instead</summary><label>Drone pitch<input class="p" type="range" min="0" max="1200" step="1"></label>
 <div class="row"><button class="d">Drone on/off</button><button data-s="-100">Semitone down</button><button data-s="-5">Fine down</button><button data-s="5">Fine up</button><button data-s="100">Semitone up</button></div>
 <label>Drone volume<input class="v" type="range" min="0" max="0.5" step="0.01" value="0.2"></label></details>`;
 const q=x=>s.querySelector(x),p=q('.p'),v=q('.v'),d=q('.d'),m=q('.saved'),g=q('.msg'),k=q('.chk'),au=q('audio');
 p.value=it.saved?it.saved.cents:it.start;if(it.saved){m.textContent='Saved';k.disabled=false;done.add(it.n)}total(items.length);
 const cs=[...s.querySelectorAll('.c')],mark=()=>cs.forEach(b=>b.classList.toggle('on',b.dataset.c===conf));mark();
 const changed=()=>{conf=null;mark();m.textContent='Not saved yet: choose It sits right or Not sure';done.delete(it.n);total(items.length);k.disabled=false};
 const hand=()=>{how='slider';extra={};changed();if(osc.length)tune(+p.value)};
 p.oninput=hand;v.oninput=()=>{if(gain)gain.gain.value=+v.value};
 const drone=(b,go)=>{const me=playing===b;quiet();if(!me){start(+p.value,+v.value);playing=b;b.classList.add('on');if(go)au.play()}};
 d.onclick=()=>drone(d,false);k.onclick=()=>drone(k,true);
 s.querySelectorAll('[data-s]').forEach(b=>b.onclick=()=>{p.value=((+p.value+ +b.dataset.s)%1200+1200)%1200;hand()});
 cs.forEach(b=>b.onclick=()=>{if(!how){g.textContent='Record your Sa first.';return}conf=b.dataset.c;mark();save()});
 const measure=async(buf,kind)=>{g.textContent='Measuring...';const a=await ac().decodeAudioData(buf);await new Promise(r=>setTimeout(r,30));
  const r=analyse(mono(a).subarray(0,a.sampleRate*20),a.sampleRate);if(r.error){g.textContent=r.error;return}
  how=kind;extra={steady:+r.steady.toFixed(2),frames:r.frames};changed();p.value=Math.round(r.cents)%1200;g.textContent='Got a clear, steady note. Now press Check with recording.'};
 q('.rec').onclick=async()=>{if(busy)return;busy=true;quiet();try{await measure(await record(i=>g.textContent='Sing Sa now... '+i),'sung')}
  catch(e){g.textContent='The microphone is not available here ('+e.name+'). Allow it, or use a phone recording.'}finally{busy=false}};
 q('.up').onclick=()=>q('.file').click();
 q('.file').onchange=async e=>{const f=e.target.files[0];if(!f)return;quiet();try{await measure(await f.arrayBuffer(),'sung-file')}catch(_){g.textContent='That file could not be read as audio.'}e.target.value=''};
 const save=async()=>{m.textContent='Saving...';
  try{const r=await fetch('save',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({n:it.n,cents:+p.value,confidence:conf,method:how,...extra})});m.textContent=r.ok?'Saved':'Not saved, please try again';if(r.ok){done.add(it.n);total(items.length)}}
  catch(_){m.textContent='Not saved: the page is no longer running'}};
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
                how = d.get("method")
                if how not in ("slider", "sung", "sung-file"):
                    raise ValueError
                steady = None if d.get("steady") is None else float(d["steady"])
            except (ValueError, KeyError, TypeError):
                return self.send(400, "text/plain", b"bad answer")
            got = read(ANSWERS, {})
            got[str(n)] = dict(cents=c, hz=round(100 * 2 ** (c / 1200), 2), confidence=conf,
                               method=how, steady=steady,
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
    with open(os.path.join(DRONE, "result_known.csv"), encoding="utf-8") as fh:
        ref = {r["clip"]: float(r["outside"]) for r in csv.DictReader(fh)}
    with open(os.path.join(DRONE, "result_unknown.csv"), encoding="utf-8") as fh:
        drone = {r["clip"]: float(r["drone_sa"]) for r in csv.DictReader(fh)}
    import numpy as np
    for it in items():
        a = got.get(str(it["n"]))
        if not a:
            print("Recording %d: no answer yet" % it["n"])
            continue
        known = ref.get(it["clip"])
        d = float(T.fold(1200 * np.log2(a["hz"] / (known or drone[it["clip"]]))))
        print("%-46s ear %.1f Hz (%s), %+.0f cents from the %s" % (
            it["clip"][:46], a["hz"], a["confidence"], d, "outside value" if known else "drone value"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--score", action="store_true")
    a = ap.parse_args()
    score() if a.score else serve(a.port)
