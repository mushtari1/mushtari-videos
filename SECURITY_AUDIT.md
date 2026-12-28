# Daily Security Audit (user 2026-12-28: "24 ghante mein security audit karna")

Every night at 2:37 AM PKT a scheduled task runs the audit and tells the user the result in Roman Urdu.

## What it checks
1. `python3 auto/tools/security_audit.py`: the 4 public repos (mushtari-videos, mushtaritrader, Mushtari-gemstone, mushtarifancylight)
   - API keys, tokens, private keys and password lines in every tracked text file and in the last 3 days of git history
   - signing keys (*.jks, *.keystore), PASSWORDS.txt, .env, credentials.json committed by mistake
   - .gitignore blocks those files
   - the 3 websites: HTTPS, http -> https redirect, keys in the live page, outside script hosts
   Report: auto/security/<date>.json (commit it). A secret is never printed (first 4 characters only).
2. Windsor `get_action_history` (read-only): every write action of the last 24 h must be one our scheduled tasks would do
   (known accounts, known action types). Flag: a failed action, a delete, an unknown client or member, a post on the
   personal accounts outside the rules, or the same post twice.
3. `list_triggers` (read-only): flag a scheduled task that is not in SCHEDULE.md, or one that failed.

## What it may fix by itself
Only safe, reversible things inside the repos: add a missing .gitignore line, remove a key from a file that was just
added (and then tell the user the key must still be changed, because git history is public).
Never: delete posts, rewrite git history, change repo or account settings, or rotate keys. Those go to the user.

## If a HIGH finding appears
Tell the user at once which key (by provider, never the value), where it was, and that he must make a new key in that
provider's dashboard and delete the old one; the new key goes in via the environment's network secrets, never into git.

## Known open item
- mushtarigemjewller.com: GitHub repo Mushtari-gemstone > Settings > Pages > tick "Enforce HTTPS" (only the user can).
  The pages already send browsers to https with a script, so it is LOW.
