# NZ001 voice through the TALAFFUZ engine, with extra STRICT keys for this episode (in memory only; talaffuz_dict.json untouched)
# Run: cd auto && python3 namaz/nz_voice.py namaz/<id>-<slug>.json   (then pad short card lines with silence if a card needs reading time, then namaz/nz_cards.py, then tools/motion_story.py)
import json, os, sys
os.environ["EL_NOTE"] = "user asked 2027-01-02 'Neki video banao, poori namaz ka tareeqa' (NZ001 Namaz part 1)"
AUTO = "/home/user/mushtari-videos/auto"; os.chdir(AUTO); sys.path.insert(0, AUTO)
import talaffuz_run as T, cinema_engine as ce
STRICT = ["नमाज़", "रुकू", "सजदे", "सजदा", "क़ौमा", "तस्बीह", "इमाम", "मुक़्तदी", "तकबीर", "क़ियाम", "इत्मीनान", "फ़ातिहा", "हदीस", "बुख़ारी"]
T.TDICT["key"] = list(dict.fromkeys(T.TDICT["key"] + STRICT))
epf = sys.argv[1]; ep = json.load(open(epf, encoding="utf-8")); eid = ep["id"]
items = ep["scenes"] + [ep["outro"]]
wd = os.path.join(AUTO, "cache", eid); os.makedirs(wd, exist_ok=True)
assert ep.get("voice") == "laksh" and ce.CAST.get("laksh", ce.LOCKED_VOICE) == "X0Kc6dUd5Kws5uwEyOnL"
T.run([s["say"] for s in items], [os.path.join(wd, f"v{k}.mp3") for k in range(len(items))], ep["voice"],
      os.path.splitext(os.path.basename(epf))[0], speed=ep.get("voice_speed", 1.0))
tot = sum(ce.dur(os.path.join(wd, f"v{k}.mp3")) for k in range(len(items))); print("speech", round(tot, 1), "s + gaps", len(items))
