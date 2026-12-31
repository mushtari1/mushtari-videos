"""Voice the Forex ki Asli Math lines (Laksh, speed 1.05, like the cycle videos) and write talaffuz jobs.
python3 fx_voice.py FX001 [FX002 ...]   -> <scratch>/fx/<id>/s<i>.mp3 + <scratch>/fx/tjobs.json"""
import sys, os, json
sys.path.insert(0, '/home/user/mushtari-videos/auto')
import cinema_engine as C
REPO = '/home/user/mushtari-videos'
SCR = os.environ.get('FX_SCRATCH', '/tmp/claude-0/s/466858583335/scratchpad/fx')
plan = json.load(open(f'{REPO}/trader/forex_plan.json', encoding='utf-8'))
EP = {e['id']: e for e in plan['episodes']}
TD = json.load(open(f'{REPO}/auto/talaffuz_dict.json', encoding='utf-8'))
jobs = []
for eid in sys.argv[1:]:
    d = f'{SCR}/{eid}'; os.makedirs(d, exist_ok=True)
    for i, l in enumerate(EP[eid]['lines']):
        f = f'{d}/s{i}.mp3'; C.voice(l['say'], f, 'laksh', speed=1.05)
        jobs.append({'mp3': f, 'bol': l['say'], 'key': [k for k in TD['key'] if k in l['say']]})
json.dump(jobs, open(f'{SCR}/tjobs.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('voiced', len(jobs))
