"""Builds the guided-tour data for the AI Gateway Field Guide.

Inputs, all next to this script:
  tour.json            chapters -> segments {do, say}
  audio/NN-id.mp3      one narration file per chapter
  words/NN-id.json     word timestamps for that file (speech-to-text of the narration itself)
Output: the <script id="tour-data"> block in index.html gets cue and caption times.

Cue and caption times come from aligning the script's words to the transcribed words, so the
page moves on the word where each segment starts.

Run: python3 build_tour.py [index.html] [--check]
"""
import difflib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith("--")]
HTML = args[0] if args else os.path.join(HERE, "index.html")
CHECK = "--check" in sys.argv

tour = json.load(open(os.path.join(HERE, "tour.json"), encoding="utf8"))


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def tokens(text):
    """Script words with their character offsets."""
    out = []
    for m in re.finditer(r"\S+", text):
        n = norm(m.group(0))
        if n:
            out.append((n, m.start(), m.end()))
    return out


def sentences(say, base):
    out = []
    for m in re.finditer(r"[^.!?]+(?:[.!?]+[\"')\]]*|$)", say):
        raw = m.group(0)
        text = raw.strip()
        if not text:
            continue
        lead = len(raw) - len(raw.lstrip())
        out.append((text, base + m.start() + lead, base + m.start() + lead + len(text)))
    return out


def duration(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True,
    )
    return float(r.stdout.strip())


def align(text, words, dur):
    """Return (start_time_at_char, end_time_at_char) functions for the chapter text."""
    toks = tokens(text)
    stt = [(norm(w["text"]), float(w["start"]), float(w["end"])) for w in words if w.get("type", "word") == "word"]
    stt = [w for w in stt if w[0]]
    sm = difflib.SequenceMatcher(a=[t[0] for t in toks], b=[w[0] for w in stt], autojunk=False)
    start = [None] * len(toks)
    end = [None] * len(toks)
    matched = 0
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            start[blk.a + k] = stt[blk.b + k][1]
            end[blk.a + k] = stt[blk.b + k][2]
            matched += 1
    # Fill gaps by linear interpolation between matched neighbours.
    known = [i for i, v in enumerate(start) if v is not None]
    if not known:
        raise SystemExit("no words aligned")
    for i in range(len(toks)):
        if start[i] is not None:
            continue
        prev = max([k for k in known if k < i], default=None)
        nxt = min([k for k in known if k > i], default=None)
        t0 = end[prev] if prev is not None else 0.0
        t1 = start[nxt] if nxt is not None else dur
        lo = prev if prev is not None else -1
        hi = nxt if nxt is not None else len(toks)
        span = hi - lo
        start[i] = t0 + (t1 - t0) * (i - lo - 1) / max(1, span - 1)
        end[i] = t0 + (t1 - t0) * (i - lo) / max(1, span - 1)
    ratio = matched / len(toks)

    def start_at(char):
        for i, (_, a, b) in enumerate(toks):
            if b > char:
                return start[i]
        return dur

    def end_at(char):
        last = 0.0
        for i, (_, a, b) in enumerate(toks):
            if a >= char:
                break
            last = end[i]
        return last

    return start_at, end_at, ratio


built = []
problems = []
for n, ch in enumerate(tour["chapters"], 1):
    stem = f"{n:02d}-{ch['id']}"
    mp3 = os.path.join(HERE, "audio", stem + ".mp3")
    wj = os.path.join(HERE, "words", stem + ".json")
    text, starts = "", []
    for i, seg in enumerate(ch["segments"]):
        if i:
            text += " "
        starts.append(len(text))
        text += seg["say"].strip()
    if not (os.path.exists(mp3) and os.path.exists(wj)):
        problems.append(f"{stem}: missing audio or words ({len(text)} chars)")
        continue
    words = json.load(open(wj, encoding="utf8"))
    if isinstance(words, dict):
        words = words.get("words", [])
    dur = duration(mp3)
    start_at, end_at, ratio = align(text, words, dur)
    r3 = lambda x: round(x, 3)
    cues = []
    for k, seg in enumerate(ch["segments"]):
        if seg.get("do"):
            cues.append({"at": 0 if k == 0 else r3(max(0.0, start_at(starts[k]) - 0.15)), "do": seg["do"]})
    caps = []
    for k, seg in enumerate(ch["segments"]):
        for (t, a, b) in sentences(seg["say"].strip(), starts[k]):
            caps.append({"at": r3(max(0.0, start_at(a) - 0.1)), "end": r3(end_at(b)), "text": t})
    caps[0]["at"] = 0
    mono = all(caps[i]["at"] <= caps[i + 1]["at"] for i in range(len(caps) - 1))
    if ratio < 0.9 or not mono:
        problems.append(f"{stem}: aligned {ratio:.0%} of words, monotonic={mono}")
    print(f"{stem}: {len(text)} chars, {dur:.1f}s, {len(cues)} cues, {len(caps)} captions, {ratio:.0%} words aligned")
    built.append({"id": ch["id"], "title": ch["title"], "audio": f"audio/{stem}.mp3", "duration": r3(dur), "cues": cues, "caps": caps})

total_chars = sum(len(" ".join(s["say"].strip() for s in ch["segments"])) for ch in tour["chapters"])
print(f"{len(tour['chapters'])} chapters, {total_chars} characters in the script")
for p in problems:
    print("PROBLEM", p)
if CHECK or len(built) != len(tour["chapters"]):
    print("Nothing written.")
    sys.exit(0 if CHECK else 1)

html = open(HTML, encoding="utf8").read()
data = json.dumps({"chapters": built}, ensure_ascii=False).replace("<", "\\u003c")
pat = re.compile(r'(<script id="tour-data" type="application/json">).*?(</script>)', re.S)
assert pat.search(html), "tour-data block not found"
html = pat.sub(lambda m: m.group(1) + data + m.group(2), html, count=1)
open(HTML, "w", encoding="utf8").write(html)
total = sum(c["duration"] for c in built)
print(f"Tour length {int(total // 60)}m {round(total % 60)}s. Injected into {HTML}.")
