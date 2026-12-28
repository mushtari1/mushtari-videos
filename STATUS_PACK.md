# WhatsApp Status pack (user's request 2026-12-19)

**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

User: "Muje neki wali aur viral wali video yaha bhe beja karo take mai whatsapp status lagado".
Send every Neki video (Seerat 5:31 AM, Qasas 8:40 PM) and the daily Viral Reel (9:13 PM) to the user in this chat with SendUserFile (display attach, status proactive), so he can put them on his WhatsApp status by hand. Nothing is posted anywhere by this.

1. Find today's videos (Asia/Karachi date): Seerat in auto/seerat_plan.json (posted_date), Qasas in auto/plan.json (the part posted today, else the `rendered` one), Viral in auto/viral_plan.json (posted today, else the `rendered` one that posts tonight).
2. Skip any video already in auto/status_sent.json.
3. `python3 auto/tools/status_pack.py <video.mp4> <Readable-Name> <date>`: WhatsApp Status takes 60 s at most, so longer videos come out as part1, part2 (status/ is not in git).
4. SendUserFile with all new files and a one-line Roman Urdu caption (what each is, "pehle part1 lagayein").
5. Add the sends to auto/status_sent.json, commit, push.
