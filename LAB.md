# Weekly lab procedure

Run once a week by a scheduled Claude task. Goal: ship ONE new option the learner can test, without breaking the pipeline.

1. Read `LEARNING.md` and `IDEAS.md`. Pick the top unchecked idea. If the learner shows a clear loser (an option with
   evidence >= 6 and lift below -0.4), you may instead retire that option from `learn.GENES` (keep at least 2 options per gene).
2. Build it behind a gene option so old behaviour stays available: add the option to `learn.GENES` and handle it in
   `clipper/render.py` (editing / layout) or `clipper/fetch.py` (picking) or `finish.py` (hook / caption).
3. Test it locally on a synthetic clip (ffmpeg testsrc2 + a sine burst) AND, if any clip is in `queue/` or `out/`,
   on a real one: render, extract frames at 1 s, 3 s and the middle, and look at them. The output must be 1080x1920,
   have audio, and the captions, hook and credit must be readable and not overlap the facecam.
4. Run `python3 -m py_compile clipper/*.py finish.py learn.py`.
5. Check the idea off in `IDEAS.md`, add a line to the changelog below, commit and push.
6. Report: what you built, how it is wired into the genes, and what the learner currently says is winning.

## Changelog
- 2026-11-18: learning loop v1 - edit genes (max_len, trim, cap_size, cap_pos, hook_style, hook_case), clip ranking by
  streamer / topic / length / hour, trend radar (game-wide Twitch clips + live streams + YouTube Shorts titles), auto-adds breakout English streamers (CLIP_LANGS).
- 2026-11-22: gene `punch` (off/on): 1.15x punch-in on the gameplay panel for 0.6 s at the loudest moment (render.punch_at / punch_chain).
  Facecam panel, captions, credit and hook are not zoomed. Tested on synthetic testsrc2 + sine burst and a real Silky cam clip.
- 2026-11-29: gene `freeze` (off/on): freezes the whole frame for 0.9 s (silent) 0.6 s before the loudest moment, with a yellow
  "WAIT FOR IT..." over the gameplay (y=1060 cam / 800 full, clear of hook, credit and captions), then plays the payoff
  (render.freeze_frame). Runs before the cold open; the freeze window is shifted when the cold open adds its flash.
  Tested on synthetic testsrc2 + sine burst (full layout) and a real HasanAbi cam clip rebuilt to 16:9.
- 2026-12-06: gene `progress` (off/on): yellow 14 px progress bar on a dark track at y=1600 (both layouts), filling left to right
  over the whole rendered clip incl. cold open / freeze (render.progress_bar; a colour strip overlaid at x=-w+w*t/dur, since
  drawbox has no time variable). Tested on synthetic testsrc2 + sine burst (full + cam, with cold open / freeze) and a real
  KaiCenat cam clip rebuilt to 16:9 (cam + full, hook burned via finish.hook_ass, stubbed transcript as whisper model was
  unreachable): 1080x1920, audio present, fill 3%/10%/50%/100% at 1 s/3 s/mid/end, clear of hook, credit, captions, facecam.
  Note: `python3 clipper/render.py` as a script fails (action_score is defined below the __main__ block); import render instead.
