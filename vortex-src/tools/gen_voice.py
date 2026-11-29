#!/usr/bin/env python3
"""Generate the mission-control voice lines with ElevenLabs.

Key is read from ~/.config/elevenlabs/key (never stored in this folder).
  python3 tools/gen_voice.py --list            # show available voices
  python3 tools/gen_voice.py --voice "Adam"    # generate sfx/v1..v5.mp3 with that voice
"""
import argparse, json, pathlib, sys, urllib.request

KEY = pathlib.Path.home() / ".config/elevenlabs/key"
OUT = pathlib.Path(__file__).resolve().parent.parent / "sfx"
LINES = {
    "v1": "Ready for takeoff.",
    "v2": "Thrusters... activated.",
    "v3": "Gear... engaged.",
    "v4": "Ready.",
    "v5": "TAKE OFF!",
}

def req(path, body=None):
    key = KEY.read_text().strip()
    r = urllib.request.Request("https://api.elevenlabs.io" + path, data=json.dumps(body).encode() if body else None,
                               headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "*/*"},
                               method="POST" if body else "GET")
    with urllib.request.urlopen(r, timeout=60) as res:
        return res.read()

def voices():
    return json.loads(req("/v1/voices"))["voices"]

ap = argparse.ArgumentParser()
ap.add_argument("--list", action="store_true")
ap.add_argument("--voice", default="Adam")
ap.add_argument("--model", default="eleven_multilingual_v2")
ap.add_argument("--stability", type=float, default=0.45)
ap.add_argument("--style", type=float, default=0.35)
ap.add_argument("--set", default="", help="save as an audition set, e.g. --set adam")
a = ap.parse_args()

if not KEY.exists():
    sys.exit(f"No key at {KEY}")
vs = voices()
if a.list:
    for v in vs:
        lab = v.get("labels") or {}
        print(f"{v['name']:<28} {v['voice_id']}  {lab.get('gender','')} {lab.get('accent','')} {lab.get('description','')} {lab.get('use_case','')}")
    sys.exit()
match = [v for v in vs if v["name"].lower().startswith(a.voice.lower())]
if not match:
    sys.exit(f"No voice named {a.voice!r}; run --list")
vid = match[0]["voice_id"]
dest = OUT / a.set if a.set else OUT
dest.mkdir(parents=True, exist_ok=True)
for k, text in LINES.items():
    audio = req(f"/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
                {"text": text, "model_id": a.model,
                 "voice_settings": {"stability": a.stability, "similarity_boost": 0.8, "style": a.style, "use_speaker_boost": True}})
    (dest / f"{k}.mp3").write_bytes(audio)
    print("wrote", dest / f"{k}.mp3", len(audio), "bytes")
if a.set:
    reg = OUT / "sets.json"
    sets = json.loads(reg.read_text()) if reg.exists() else []
    sets = [x for x in sets if x["id"] != a.set] + [{"id": a.set, "name": match[0]["name"]}]
    reg.write_text(json.dumps(sets, indent=1))
