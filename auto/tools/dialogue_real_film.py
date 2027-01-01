# DIALOGUE version of a REAL motion film (user 2027-01-01, Aakhri Call: "Ye kahani mein abhi voice over hai, ye aapas mein
# kyun nahi baat kar rahe?" -> "Haan dialogue banao"). Same clips as the narrated film (tools/real_film.py), recut; the
# characters talk to each other, each with his own CAST voice; the narrator (Laksh) says only a few linking lines.
#
#   cd auto && python3 tools/dialogue_real_film.py film/aakhri-call/ep1v2/AC01v2d.json ../film/aakhri-call/AC01v2d-aakhri-call-ep1.mp4
#   DLG_STAGE=voice stops after the voices (prints every line's length).
#
# Script: "shots" = the picture timeline (clip name from clips/<clips_from>/, "d" seconds on screen, optional "ss" start
# inside the clip, "crop" [zoom, cx, cy] punch-in, "cut" dissolve|cut|black, "tag", "sfx"); "lines" = the dialogue in order
# (shot + "at" seconds into it, or right after the line before + "gap"; "who", "voice" = CAST name or "narrator",
# "text" Urdu for the checks, "say" Devanagari for the voice, "roman" + "hl" for the subtitles; "phone" = phone-line sound,
# "off" = off-screen (a touch softer), "thought" = soft echo; "reuse" = an already paid take with the same voice + text).
# A line may run past its shot's end (J/L cuts). No lip sync: lines go on listeners, wide / back / profile / POV shots,
# phone shots in half shadow, or clips whose own mouth already moves.
# Voices are never sped up (speed <= 1.0). Clips are slowed at most 1.25x, then their last frame is held.
import json, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(HERE); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "tools"))
from PIL import Image, ImageDraw, ImageFont
import cinema_engine as C
import real_film as R

W, H, FPS, TH = R.W, R.H, R.FPS, R.TH
q, run, log = R.q, R.run, R.log
NARR_SPEED = 0.97

def vid_of(l):
    return C.LOCKED_VOICE if l["voice"] == "narrator" else C.CAST[l["voice"]]

def voice_stage(ep, wd):
    items = ep["lines"] + [ep["outro"]]; sp = []
    for k, l in enumerate(items):
        say = l.get("say") or l["text"]
        if re.search(r"क़िस्त|किस्त|قسط|\bqist\b", say + l.get("text", ""), re.I): raise SystemExit(f"line {k}: 'qist' - use 'episode'")
        v = os.path.join(wd, f"v{k}.mp3"); name = l.get("voice", "narrator")
        speed = min(1.0, float(l.get("speed", NARR_SPEED if name == "narrator" else 1.0)))  # never faster than normal
        if l.get("reuse") and not os.path.exists(v):
            shutil.copy(l["reuse"], v); shutil.copy(l["reuse"] + ".key", v + ".key")
        vn = "cast_bilal" if name == "narrator" else name  # cast_bilal = Laksh (VOICE LOCK)
        C.voice(say, v, vn, speed=speed, stability=float(l.get("stab", 0.45)), style=float(l.get("style", 0.35)))
        t = os.path.join(wd, f"t{k}.wav")
        # no muffling (user 2027-01-01: "awaaz dabi dabi"): only the phone line is band-passed, kept clear
        fx = "highpass=f=260,lowpass=f=4200,equalizer=f=2000:t=q:w=1:g=3," if l.get("phone") else ""
        keep = 0.5 if l.get("keep_pause") else 0.26  # pauses inside a line cut down (user: "ek word bolta hai phir chup")
        src = open(v + ".key", encoding="utf-8").read() + "|" + fx + f"|{keep}|ln16"
        if not os.path.exists(t) or not os.path.exists(t + ".src") or open(t + ".src", encoding="utf-8").read() != src:
            run(["ffmpeg", "-y", "-v", "error", "-i", v, "-af",
                 "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.04,areverse,"
                 f"silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.06,areverse,"
                 f"silenceremove=stop_periods=-1:stop_duration={keep}:stop_threshold=-42dB:stop_silence={keep},"
                 f"{fx}loudnorm=I=-16:TP=-2:LRA=9,aformat=channel_layouts=stereo",
                 "-ar", "44100", "-ac", "2", t])
            r = subprocess.run(["ffmpeg", "-hide_banner", "-i", t, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
            li = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])  # short lines: loudnorm alone leaves them quiet, so set the gain exactly
            g = max(-6.0, min(12.0, -16.0 - li))
            if abs(g) > 0.3:
                run(["ffmpeg", "-y", "-v", "error", "-i", t, "-af", f"volume={g:.2f}dB,alimiter=limit=0.9:level=false", t + ".g.wav"]); os.replace(t + ".g.wav", t)
            open(t + ".src", "w", encoding="utf-8").write(src)
        sp.append(C.dur(t))
    return sp

def timeline(ep, speech):
    """Shot starts: a shot without "d" lasts until its last line ends + tail (at least dmin). A line starts at
    shot start + "at", but never before the line before has ended + "gap" (quick replies, no dead air)."""
    shots = ep["shots"]; lines = ep["lines"]; starts, D, lt = [], [], [None] * len(lines); prev_end = 0.0; t = 0.0
    for i, s in enumerate(shots):
        starts.append(t); last = None
        for k, l in enumerate(lines):
            if l["shot"] != s["shot"]: continue
            t0 = max(t + float(l.get("at", 0.2)), prev_end + float(l.get("gap", 0.25)))
            lead = float(s.get("lead", 0)) if s.get("talk") else 0.0  # lead: still first frame held while a black fade clears
            if s.get("talk") and abs(t0 - (t + lead)) > 0.001 and i > 0:  # lip-sync shot: the picture must start with its line
                t0 = max(t0, t + lead); D[-1] = q(D[-1] + t0 - lead - t); t = q(t0 - lead); starts[-1] = t
            lt[k] = q(t0); prev_end = lt[k] + speech[k]; last = prev_end
            log(f"  {k:2d} {l['shot']} {l['who']:8s} {lt[k]:6.2f}-{prev_end:6.2f} ({speech[k]:.2f}s)")
        d = float(s["d"]) if "d" in s else max(float(s.get("dmin", 2.4)), (last - t + float(s.get("tail", 0.35))) if last else 0)
        D.append(q(d)); t = q(t + d)
    od = q(0.5 + speech[-1] + 2.2); lt.append(q(t + 0.5)); starts.append(t); D.append(od)
    return starts, D, lt

def seg(src, is_clip, d, out, ss=0.0, crop=None, move="out", talk=False, lead=0.0):
    if os.path.exists(out): return out
    if is_clip:
        cd = C.dur(src) - ss; f = 1.0 if talk else min(1.25, max(1.0, d / max(0.1, cd - 0.05)))  # never slow a lip-sync clip
        cr = ""
        if crop:
            z, cx, cy = crop
            cr = f"crop=iw/{z}:ih/{z}:(iw-iw/{z})*{cx}:(ih-ih/{z})*{cy},"
        ld = f"tpad=start_mode=clone:start_duration={lead:.3f}," if lead else ""
        vf = (f"trim=start={ss:.3f},setpts=PTS-STARTPTS,{cr}setpts={f:.4f}*PTS,{ld}tpad=stop_mode=clone:stop_duration={max(0.0, d - cd * f) + 1:.3f},"
              f"framerate=fps={FPS},scale={W}:{H}:flags=lanczos,{R.GRADE},trim=duration={d:.4f},setpts=PTS-STARTPTS,format=yuv420p")
        cmd = ["ffmpeg", "-y", "-v", "error", "-threads", TH, "-i", src, "-vf", vf]
        run(cmd + ["-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-threads", TH, "-an", out])
        if C.dur(out) < d - 0.02: os.remove(out); raise SystemExit(f"segment {out} came out short")
        return out
    return R.seg(src, False, d, out, move)

def label_sub(text, hl, who):
    lay = R.sub_png(text, hl, None)
    if who and who != "NARRATOR":
        d = ImageDraw.Draw(lay); f = ImageFont.truetype(R.DEJ, 34); t = who + ":"
        d.text(((W - d.textlength(t, font=f)) / 2, int(H * .705) - 50), t, font=f, fill=(150, 215, 255), stroke_width=4, stroke_fill=(0, 0, 0))
    return lay

def overlay_track(ep, wd, starts, D, lt, speech):
    od = os.path.join(wd, "ov"); os.makedirs(od, exist_ok=True)
    for f in os.listdir(od): os.remove(os.path.join(od, f))
    total = starts[-1] + D[-1]; events = []
    for k, l in enumerate(ep["lines"]):
        t0, sp = lt[k], speech[k]; ch = R.chunks(l.get("roman", "")); L = sum(len(c) for c in ch) or 1; acc = t0
        nxt = lt[k + 1] if k + 1 < len(ep["lines"]) else starts[-1]
        for i, c in enumerate(ch):
            t1 = acc + sp * len(c) / L; end = t1 if i < len(ch) - 1 else min(nxt - 0.04, t1 + 0.35)
            events.append((q(acc), q(end), "sub", (c, l.get("hl", []), l.get("who")))); acc = t1
    for i, s in enumerate(ep["shots"]):
        if s.get("tag"): events.append((q(starts[i] + 0.35), q(starts[i] + 0.35 + 2.6), "tag", s["tag"]))
    events.append((q(starts[-1] + 0.5), q(total), "outro", None))
    cuts = sorted({0.0, q(total)} | {e[0] for e in events} | {e[1] for e in events})
    for e in events:
        if e[2] == "tag":
            for i in range(1, 10): cuts.append(q(e[0] + i / FPS)); cuts.append(q(e[1] - i / FPS))
        if e[2] == "outro":
            for i in range(1, 24): cuts.append(q(e[0] + i / FPS))
    cuts = sorted(set(c for c in cuts if 0 <= c <= total)); hand = R.handle_layer(ep); outro = R.outro_layer(ep)
    import numpy as np
    lst, cache = [], {}
    for a, b in zip(cuts, cuts[1:]):
        if b - a < 0.5 / FPS: continue
        m = (a + b) / 2; key = []; lay = hand.copy()
        for t0, t1, kind, p in events:
            if not (t0 <= m < t1): continue
            if kind == "sub": lay.alpha_composite(label_sub(p[0], {h.lower() for h in p[1]}, p[2])); key.append(("s", p[0], p[2]))
            elif kind == "tag":
                fa = min(1, (m - t0) / 0.3, (t1 - m) / 0.3); sl = 1 - min(1, (m - t0) / 0.3)
                lay.alpha_composite(R.tag_layer(p, fa, sl)); key.append(("t", p, round(fa, 2), round(sl, 2)))
            elif kind == "outro":
                fa = min(1, (m - t0) / 0.8)
                if fa < 1:
                    arr = np.array(outro); arr[..., 3] = (arr[..., 3] * fa).astype("uint8"); lay.alpha_composite(Image.fromarray(arr))
                else: lay.alpha_composite(outro)
                key.append(("o", round(fa, 2)))
        key = tuple(key)
        if key not in cache:
            p = os.path.join(od, f"o{len(cache):04d}.png"); lay.save(p); cache[key] = p
        lst.append((cache[key], b - a))
    f = os.path.join(wd, "ov.txt")
    with open(f, "w") as fh:
        fh.write("ffconcat version 1.0\n")
        for p, d in lst: fh.write(f"file '{os.path.abspath(p)}'\nduration {d:.5f}\n")
        fh.write(f"file '{os.path.abspath(lst[-1][0])}'\n")
    log(f"overlay: {len(cache)} pictures, {len(lst)} pieces"); return f

def audio_mix(ep, wd, starts, D, lt, total):
    items = ep["lines"] + [ep["outro"]]; ins, fl = [], []
    for k in range(len(items)):
        ins += ["-i", os.path.join(wd, f"t{k}.wav")]; ms = int(lt[k] * 1000)
        fl.append(f"[{k}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={ms}|{ms},apad,atrim=0:{total:.3f}[v{k}]")
    n = len(items)
    fl.append("".join(f"[v{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0,asplit=2[voice][key]")
    ins += ["-i", R.music_bed(ep, total, wd)]; mi = n
    shots = ep["shots"]; rise = [i for i, s in enumerate(shots) if s["shot"] in ep.get("music_rise", [])]; expr = "1"
    for i in rise:
        a, b = starts[i], starts[i] + D[i]; expr += f"+0.7*min(1,max(0,(t-{a:.2f})/0.6))*min(1,max(0,({b:.2f}-t)/0.8))"
    a = starts[-1]; expr += f"+0.9*min(1,max(0,(t-{a:.2f})/0.5))"
    mv = float(ep.get("music_volume", 0.2))
    fl.append(f"[{mi}:a]atrim=0:{total:.3f},volume='{mv}*({expr})':eval=frame,afade=t=in:d=1.2,afade=t=out:st={total - 2.0:.3f}:d=2.0[mus];"
              f"[mus][key]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=500:makeup=1[duck]")
    mix = ["[voice]", "[duck]"]; idx = mi + 1
    os.environ["SFX_NO_XI"] = "1"  # saved / free sounds only (no credits)
    for i, s in enumerate(shots):
        p = s.get("sfx_file") or (C.sfx(s["sfx"], D[i] + 1) if s.get("sfx") else None)
        if not p: continue
        if not os.path.isabs(p) and not os.path.exists(p): p = os.path.join("assets", "sfx", p)
        d = D[i] + 0.4; vol = float(s.get("sfx_vol", ep.get("sfx_volume", 0.3))); ms = int(starts[i] * 1000)
        ins += ["-stream_loop", "-1", "-i", p]
        fl.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,atrim=0:{d:.3f},volume={vol},"
                  f"afade=t=in:d=0.3,afade=t=out:st={max(0, d - 0.7):.3f}:d=0.7,adelay={ms}|{ms},apad,atrim=0:{total:.3f}[s{i}]")
        mix.append(f"[s{i}]"); idx += 1
    for j, (shot, f_, at, vol) in enumerate(ep.get("sfx_hits", [])):
        i = next(x for x, s in enumerate(shots) if s["shot"] == shot) if shot != "OUTRO" else len(shots)
        if f_.startswith("synth:"):
            _, kind, L = f_.split(":"); p = R.synth(kind, float(L), wd); at = at - float(L) if kind == "riser" else at
        else: p = f_ if os.path.exists(f_) else os.path.join("assets", "sfx", f_)
        ms = max(0, int((starts[i] + at) * 1000))
        ins += ["-i", p]; fl.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms},apad,atrim=0:{total:.3f}[h{j}]")
        mix.append(f"[h{j}]"); idx += 1
    rt = float(ep.get("room_tone", 0.0))
    if rt:
        ins += ["-f", "lavfi", "-t", f"{total:.3f}", "-i", "anoisesrc=color=brown:a=1:r=48000"]
        fl.append(f"[{idx}:a]lowpass=f=420,highpass=f=40,volume={rt},aformat=channel_layouts=stereo,afade=t=in:d=1,afade=t=out:st={total - 1.5:.3f}:d=1.5[rt]")
        mix.append("[rt]"); idx += 1
    fl.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0,alimiter=limit=0.89:level=false[a]")
    out = os.path.join(wd, "story_audio.wav")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fl), "-map", "[a]", "-ar", "48000", out]); return out

def render(ep, wd, starts, D, lt, speech, out):
    shots = ep["shots"]; n = len(shots); keep = os.path.join("clips", ep.get("clips_from", ep["id"]))
    trans = [{"dissolve": ("fade", 0.30), "cut": ("fade", 1 / FPS), "black": ("fadeblack", 0.70)}[s.get("cut", "dissolve")] for s in shots]
    total = q(starts[-1] + D[-1]); sd = os.path.join(wd, "seg"); os.makedirs(sd, exist_ok=True); segs = []
    for k in range(n + 1):
        ov = trans[k][1] if k < n else 0
        if k < n:
            s = shots[k]; src = os.path.join(keep, s["clip"] + ".mp4"); ss = float(s.get("ss", 0)); crop = s.get("crop")
            tag = f"{s['shot'].replace('/', '_')}_{s.get('lead', 0)}_{ss}_{crop}_{q(D[k] + ov):.3f}_{int(os.path.getmtime(src))}".replace(" ", "").replace(",", "-").replace("[", "").replace("]", "")
            segs.append(seg(src, True, q(D[k] + ov), os.path.join(sd, tag + ".mp4"), ss, crop, talk=bool(s.get("talk")), lead=float(s.get("lead", 0))))
        else:
            src = os.path.join(keep, ep["outro"].get("img_from_shot", shots[-2]["shot"]) + ".jpg")
            segs.append(seg(src, False, q(D[k]), os.path.join(sd, f"OUTRO_{q(D[k]):.3f}.mp4"), move="out"))
    for f in os.listdir(sd):
        if os.path.join(sd, f) not in segs: os.remove(os.path.join(sd, f))
    ovf = overlay_track(ep, wd, starts, D, lt, speech)
    aud = audio_mix(ep, wd, starts, D, lt, total)
    intro = ep.get("intro", {}); isec = float(intro.get("seconds", 0)); ifile = intro.get("path")
    full = os.path.join(wd, "full_audio.wav")
    run(["ffmpeg", "-y", "-v", "error", "-t", f"{isec}", "-i", ifile, "-i", aud, "-filter_complex",
         f"[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{isec},apad,atrim=0:{isec}[i];[1:a]aformat=channel_layouts=stereo[s];[i][s]concat=n=2:v=0:a=1[a]",
         "-map", "[a]", full])
    comp = os.path.join(wd, "full_audio_c.wav")
    run(["ffmpeg", "-y", "-v", "error", "-i", full, "-af", "acompressor=threshold=-22dB:ratio=2.5:attack=8:release=250:makeup=2,"
         "alimiter=limit=0.8:level=false", comp]); os.replace(comp, full)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", full, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex("{"):r.rindex("}") + 1]); norm = os.path.join(wd, "full_audio_norm.m4a")
    run(["ffmpeg", "-y", "-v", "error", "-i", full, "-af",
         f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
         f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", norm])
    ins, fl = [], []
    for p in segs: ins += ["-i", p]
    for i in range(len(segs)): fl.append(f"[{i}:v]settb=AVTB,fps={FPS},format=yuv420p[g{i}]")
    cur, acc = "g0", q(D[0] + trans[0][1])
    for i in range(1, len(segs)):
        kind, o = trans[i - 1]; off = q(acc - o)
        fl.append(f"[{cur}][g{i}]xfade=transition={kind}:duration={o:.4f}:offset={off:.4f}[x{i}]"); cur = f"x{i}"
        acc = q(off + D[i] + (trans[i][1] if i < n else 0))
    oi = len(segs); ins += ["-f", "concat", "-safe", "0", "-i", ovf]; lb = int(ep.get("letterbox_px", 0))
    lbf = f",drawbox=x=0:y=0:w=iw:h={lb}:color=black:t=fill,drawbox=x=0:y=ih-{lb}:w=iw:h={lb}:color=black:t=fill" if lb else ""
    fl.append(f"[{cur}]{R.GRAIN},vignette=angle=PI/5.5{lbf},trim=duration={total:.4f},setpts=PTS-STARTPTS[base];"
              f"[{oi}:v]fps={FPS},format=rgba[ov];[base][ov]overlay=0:0:eof_action=repeat:format=auto,format=yuv420p[story]")
    ii = oi + 1; ins += ["-t", f"{isec}", "-i", ifile]
    fl.append(f"[{ii}:v]fps={FPS},scale={W}:{H},setsar=1,trim=duration={isec},setpts=PTS-STARTPTS,format=yuv420p[intro];"
              f"[story]setsar=1[st];[intro][st]concat=n=2:v=1:a=0[v]")
    tmp = out + ".part.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-stats_period", "30", *ins, "-i", norm, "-filter_complex", ";".join(fl),
         "-map", "[v]", "-map", f"{ins.count('-i')}:a", "-c:v", "libx264", "-preset", "medium", "-b:v", os.environ.get("REAL_VBR", "3900k"),
         "-maxrate", "5500k", "-bufsize", "9000k", "-pix_fmt", "yuv420p", "-threads", TH, "-filter_complex_threads", TH, "-c:a", "copy",
         "-shortest", "-movflags", "+faststart", tmp])
    os.replace(tmp, out)
    log(f"RENDER OK {out} {C.dur(out):.1f}s {os.path.getsize(out) / 1e6:.1f} MB (story {total:.1f}s)")

def main(js, out):
    ep = json.load(open(js, encoding="utf-8")); wd = os.path.join("cache", ep["id"]); os.makedirs(wd, exist_ok=True)
    speech = voice_stage(ep, wd)
    starts, D, lt = timeline(ep, speech)
    log(f"story {starts[-1] + D[-1]:.1f}s + intro {ep['intro']['seconds']}s = {starts[-1] + D[-1] + ep['intro']['seconds']:.1f}s; credits this run: {C.CREDITS_LOG}")
    if os.environ.get("DLG_STAGE") == "voice": return
    render(ep, wd, starts, D, lt, speech, out)

if __name__ == "__main__": main(sys.argv[1], sys.argv[2])
