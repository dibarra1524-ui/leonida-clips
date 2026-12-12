# Togi Scoop: TOGI fan-clip pipeline (@togiscoop)

YouTube blocks cloud servers, so downloading happens on David's Windows PC.

1. **PC (hourly, Task Scheduler "TogiScoopFetch")**: `C:\Users\ndic0\Videos\togi\togi_fetch.py`
   downloads new @ShaneStoffer uploads as audio (`audio\<id>.m4a` + `.json`) and the picked
   moments listed in `togi/picks/index.json` (`sections\<id>_<n>.mp4`). Log: `fetch_log.txt`.
2. **Claude task "TOGI clips" (bound to the PC)**: stages new audio, shrinks it to 24k opus and
   pushes `togi/audio/<id>.opus` -> GitHub Action `togi_transcribe.yml` writes
   `togi/transcripts/<id>.json/.txt` (word timings).
3. Same task: reads each new transcript, picks the best 25-60 s moments -> `togi/picks/<id>.json`,
   then `python3 togi/togi.py index` (-> picks/index.json, which the PC downloads).
4. Same task: stages new sections, `python3 togi/togi.py render SECTION VIDEO N` -> `togi/out/<id>_<n>.mp4`
   (one speaker: face crop via models/yunet.onnx; otherwise blurred-pad frame; word-by-word captions; hook 0-3 s).
5. Posting to Instagram @togiscoop via Windsor once that account is connected there.

Rules: no gambling/casino/betting segments, no drug how-to or medical advice, nothing sexual, no slurs.
Pay: TOGI's own program (Discord #become-a-clipper): trial at 1M total views, main team at 5M.
Needs `pip install "opencv-python-headless<5" numpy`.

## Covers (required for every post)
After rendering <id>_<n>, make its cover:
`pip install --break-system-packages -q rembg onnxruntime pillow` then
`python3 togi/cover.py <staged section mp4> "<hook>" togi/out/<id>_<n>_cover.jpg`
It finds TOGI's face (SFace match to togi/assets/togi_ref.npy), cuts him out and puts the hook in big Anton text.
Read the JPEG: TOGI's face big and clear, hook readable. If it prints "face of anyone" or "no face", mark the pick skip (no TOGI face).
Commit it with the clip. On Instagram create_video_post pass `cover_url` = raw URL of the cover (never the default first frame).

## YouTube limit
Windsor's free plan allows 1 YouTube upload per day (resets midnight Pacific). Upload to YouTube only for the first post of the
Pacific day; later posts go to Instagram only (record "youtube_video_id": null). Don't retry after a limit error.
