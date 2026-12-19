# WhatsApp Status pack (user's request 2026-12-19)

User: "Muje neki wali aur viral wali video yaha bhe beja karo take mai whatsapp status lagado".
Send every Neki video (Seerat 5:31 AM, Qasas 8:40 PM) and the daily Viral Reel (9:13 PM) to the user in this chat with SendUserFile (display attach, status proactive), so he can put them on his WhatsApp status by hand. Nothing is posted anywhere by this.

1. Find today's videos (Asia/Karachi date): Seerat in auto/seerat_plan.json (posted_date), Qasas in auto/plan.json (the part posted today, else the `rendered` one), Viral in auto/viral_plan.json (posted today, else the `rendered` one that posts tonight).
2. Skip any video already in auto/status_sent.json.
3. `python3 auto/tools/status_pack.py <video.mp4> <Readable-Name> <date>`: WhatsApp Status takes 60 s at most, so longer videos come out as part1, part2 (status/ is not in git).
4. SendUserFile with all new files and a one-line Roman Urdu caption (what each is, "pehle part1 lagayein").
5. Add the sends to auto/status_sent.json, commit, push.
