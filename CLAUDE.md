# Leonida Replay: master index (read first, every run)

Automated GTA VI clip page: Instagram/TikTok @leonidareplay.gg, YouTube "Leonida Replay". Feeds Content Rewards campaigns.

## Rules since the 12/2026 reset
- Campaign posts: ONE per run (6 runs/day), a single clip needs 7+/10, or a ranked compilation (combo.py).
  Plus one daily big-streamer "reach" post at 1 pm (no #ad, not submitted).
- Hooks: tease what the viewer will see; put a real number in the hook when the clip has one ("LACY loses $40K").
- Glitch/exploit REACTIONS are fine; step-by-step tutorials are not. Episodes (YouTube) still skip all glitch clips.
- Every campaign post must be submitted within 30 min (submit task on David's PC). PC tasks can get suspended when
  the PC is off; a cloud watchdog re-enables them every 2 h from 10:17 to 18:17.
- Judge posts by money, not views: a campaign post's value is its campaign payout (campaigns/earnings.md).

## Files
- CAMPAIGN_PLAYBOOK.md, RULES.md, LEARNING.md, IDEAS.md, LAB.md, EPISODE_RUN.md (daily YouTube episode review).
- clipper/fetch.py (pull + render clips), finish.py (hook/caption/post bookkeeping), combo.py, learn.py (edit genes).
- streamers.json, campaigns/registry.json (joined campaigns), campaigns/full.json, campaigns/submissions.md,
  campaigns/earnings.md (scout's earnings snapshots).
- tools/yt/ (chapter rules + title/thumbnail checker), tools/transcribe/ (voice-note transcription job).

## Daily log
Every scheduled run appends ONE line to LOG.md: `- <UTC time> | <task> | <what happened / what failed>`.
Read the last 20 lines of LOG.md at the start of a run to see what other runs did.

## TOGI covers (since 12/11, required for every TOGI post)
- Before posting a TOGI clip, make its cover: `python3 togi/cover.py <section mp4> "<hook>" togi/out/<id>_<n>_cover.jpg`
  (needs `pip install rembg onnxruntime opencv-python-headless pillow`; it finds TOGI's face, cuts him out, puts the hook in big Anton text).
  Look at the JPEG. It must show TOGI's face and the hook. Commit + push it before posting.
- Instagram create_video_post: pass `cover_url` = the raw GitHub URL of that JPEG (not thumb_offset). Never post TOGI with the default first-frame cover.
- If cover.py prints "face of anyone" or "no face", pick a different clip or skip posting this run.
- Covers for oeQ18oV-jlM_1..4 already exist in togi/out/.
