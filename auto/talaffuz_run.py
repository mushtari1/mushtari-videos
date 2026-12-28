"""TALAFFUZ ENGINE driver (user 2026-12-28): voice every line from its Devanagari text, LISTEN to it (tools/talaffuz.py),
remake wrong lines (max 3 takes), keep the best take, write auto/talaffuz/<name>.json. Used by gem_class.py and cinema scripts.
CLI for cinema_engine scripts (scenes + outro with a Devanagari "say"):  python3 talaffuz_run.py <script.json>
then render as usual; the checked takes are already in cache/<id>/v<k>.mp3, so the engine reuses them."""
import json, os, re, shutil, subprocess, sys
import cinema_engine as ce
AUTO = os.path.dirname(os.path.abspath(__file__))
TDICT = json.load(open(os.path.join(AUTO, "talaffuz_dict.json"), encoding="utf-8"))
WPY = os.environ.get("TALAFFUZ_PY", "/tmp/claude-0/s/466858583335/scratchpad/ov-venv/bin/python")

def run(lines, files, vname, name, speed=1.0, tries=3):
    """lines: Devanagari texts; files: v<k>.mp3 paths. Raises SystemExit 'TALAFFUZ: BLOCKED' if a line stays wrong."""
    for b in lines:
        if re.search(r"[\u0600-\u06FFA-Za-z]", b): raise SystemExit(f"TALAFFUZ: voice text must be only Devanagari: {b[:50]}")
    n = len(lines); cache = os.path.dirname(files[0]); memo_f = os.path.join(cache, "talaffuz.json")
    memo = json.load(open(memo_f, encoding="utf-8")) if os.path.exists(memo_f) else {}
    done, takes = {}, {i: [] for i in range(n)}
    for rnd in range(tries):
        todo = [i for i in range(n) if i not in done]
        if not todo: break
        jobs = []
        for i in todo:
            ce.voice(lines[i], files[i], vname, speed=speed)
            sig = f"{os.path.getsize(files[i])}|{lines[i]}"
            if memo.get(files[i], {}).get("sig") == sig: continue
            jobs.append({"mp3": files[i], "bol": lines[i], "key": [k for k in TDICT["key"] if k in lines[i]], "sig": sig})
        if jobs:
            jf, rf = os.path.join(cache, "tjobs.json"), os.path.join(cache, "tres.json")
            json.dump(jobs, open(jf, "w", encoding="utf-8"), ensure_ascii=False)
            if subprocess.run([WPY, "-I", os.path.join(AUTO, "tools", "talaffuz.py"), jf, rf]).returncode != 0:
                raise SystemExit("TALAFFUZ: listening engine failed")
            for j, res in zip(jobs, json.load(open(rf, encoding="utf-8"))):
                res["sig"] = j["sig"]; memo[j["mp3"]] = res
            json.dump(memo, open(memo_f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        for i in todo:
            res = memo[files[i]]
            if res["ok"]: done[i] = res; continue
            keep = files[i][:-4] + f".t{rnd}.mp3"; shutil.copy(files[i], keep); takes[i].append((res["score"], keep, res))
            ce.log(f"  talaffuz: line {i + 1} take {rnd + 1} wrong {[b['word'] for b in res['bad']]} -> naya take")
            if rnd < tries - 1:
                for x in (files[i], files[i] + ".key", files[i][:-4] + ".fit.mp3"):
                    if os.path.exists(x): os.remove(x)
                memo.pop(files[i], None)
    bad = []
    for i in range(n):
        if i in done: continue
        _, keep, res = max(takes[i], key=lambda t: t[0])
        shutil.copy(keep, files[i]); memo[files[i]] = dict(res, sig=f"{os.path.getsize(files[i])}|{lines[i]}"); bad.append((i + 1, res))
    json.dump(memo, open(memo_f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.makedirs(os.path.join(AUTO, "talaffuz"), exist_ok=True)
    json.dump({"lines": [{"n": i + 1, "bol": lines[i], "score": memo[files[i]]["score"], "ok": memo[files[i]]["ok"], "bad": memo[files[i]]["bad"]}
                         for i in range(n)]}, open(os.path.join(AUTO, "talaffuz", f"{name}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if bad and os.environ.get("TALAFFUZ_ALLOW") != "1":
        raise SystemExit("TALAFFUZ: BLOCKED " + "; ".join(f"line {k}: {[b['word'] for b in r['bad']]}" for k, r in bad))
    ce.log("TALAFFUZ: OK, har line sun kar check ho gayi")
    return files

if __name__ == "__main__":  # cinema_engine scripts
    epf = sys.argv[1]; ep = json.load(open(epf, encoding="utf-8")); eid = ep.get("id") or os.path.splitext(os.path.basename(epf))[0]
    items = ep["scenes"] + ([ep["outro"]] if isinstance(ep.get("outro"), dict) else [])
    miss = [k for k, s in enumerate(items) if not s.get("say")]
    if miss: raise SystemExit(f"TALAFFUZ: lines without a Devanagari 'say': {miss}")
    wd = os.path.join(AUTO, "cache", eid); os.makedirs(wd, exist_ok=True)
    run([s["say"] for s in items], [os.path.join(wd, f"v{k}.mp3") for k in range(len(items))], ep.get("voice", ce.LOCKED_VOICE),
        os.path.splitext(os.path.basename(epf))[0], speed=ep.get("voice_speed", 1.15))
