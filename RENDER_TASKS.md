# Render-only tasks (since 2026-12-13)

Why: the daily POSTING tasks (with the Windsor connector) run in an environment where the ElevenLabs and
Gemini keys do not work (401/403), and new scheduled tasks cannot be given the Windsor connector. So every
brand has two scheduled tasks:

| Brand | RENDER task (Default env, keys work, NO Windsor) | POSTING task (Windsor) |
|---|---|---|
| Neki Fajr Seerat | 11:07 PM PKT (night before) | 5:31 AM |
| Afroz Merchant Kamyabi ki Kahani | 7:21 AM | 8:37 AM |
| Neki Qasas ul Anbiya | 3:31 PM | 4:40 PM |
| Mushtari Wafa | 4:47 PM | 5:42 PM |
| Mushtari Trader | 6:41 PM | 7:45 PM |

A RENDER task follows the brand's *_AUTOMATION.md for setup, picking, script writing, rendering and frame
checks ONLY, then commits + pushes the mp4/script and sets the episode status to `rendered` in the plan.
It NEVER posts anything and never calls Windsor. If the next episode is already `rendered`, it does nothing.
If ElevenLabs text-to-speech or Gemini images are refused (401/403), it stops without rendering and leaves
the status as it was (the posting task then makes the video itself with the fallback voice).
(Note: ElevenLabs `/v1/user` always answers 401 "missing user_read" with this key; that is normal. Test the
key with `/v1/models` or a real TTS call instead.)

The POSTING task sees `rendered` and just posts (its guide says so).
