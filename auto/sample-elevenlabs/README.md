# Neki sample — ElevenLabs pipeline (Hazrat Adam AS, Part 4)

Sirf SAMPLE. Post nahi karna, main par merge nahi karna, plan.json nahi badalna.
Script: Al-Baqarah 2:37-39, Al-A'raf 7:23-25 — 8 lines, ~65-70 s. Kisi Nabi/farishte ki tasveer nahi; sirf maahol, aakhir mein aam aadmi peeche se dua karta hua.

## Setup (naya session)
```
pip install --break-system-packages -q elevenlabs fonttools brotli
apt-get install -y -q fonts-noto-core
# Noto Nastaliq Urdu (Arabic + Latin subsets, the Latin one is only for "...")
cd /tmp && npm pack -q @fontsource/noto-nastaliq-urdu && tar xzf fontsource-noto-nastaliq-urdu-*.tgz
python3 -c "
from fontTools.ttLib import TTFont
for src,dst in [('arabic-700','NotoNastaliqUrdu-700.ttf'),('arabic-400','NotoNastaliqUrdu-400.ttf'),('latin-700','NotoNastaliqUrdu-Latin-700.ttf')]:
    f=TTFont(f'package/files/noto-nastaliq-urdu-{src}-normal.woff2'); f.flavor=None; f.save('/usr/local/share/fonts/'+dst)"
fc-cache -f
```
Key: `ELEVENLABS_API_KEY` env var (Image & Video API needs Pro plan + "Image & Video/Flows" permission on the key).

## Run (cd auto/sample-elevenlabs; everything cached in ./work, reruns don't re-spend credits)
```
python3 make.py credits before
python3 make.py voices                      # pick a deep, older male Urdu/Hindi storyteller
python3 make.py addvoice <public_owner_id> <voice_id> "Neki Narrator"
python3 make.py tts                         # eleven_v3 (language ur); fallback: python3 make.py tts eleven_multilingual_v2
python3 make.py images                      # gemini-3-pro-image, 9:16, 2K
python3 make.py video 1                     # ONE veo-3.1-fast clip first -> python3 make.py credits after_1video
python3 make.py videos                      # rest (scenes without a clip fall back to slow zoom in compose)
python3 make.py music 72000                 # ElevenLabs music, instrumental, very soft
python3 compose.py ../../islamic/sample-003-adam-4-elevenlabs.mp4
python3 make.py credits after
```
Output: 1080x1920, 30 fps, voice + music at ~13%, end text "یا اللہ، ہماری توبہ قبول فرما... آمین", @mushtarieneki in corner.
