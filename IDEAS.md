# Ideas backlog

The weekly lab run builds the top unchecked idea, tests it, and adds it to `learn.GENES` as a new option so the
learner can measure it against what is already there. Add new ideas at the bottom any time. Check one off when it ships.

## Editing
- [x] Punch-in zoom (1.15x for 0.6 s) on the loudest moment of the clip (2026-11-22: gene `punch` on/off; gameplay panel only, skipped when no peak stands 6 dB over the median)
- [x] Freeze-frame + "WAIT FOR IT" on the beat right before the payoff, then unfreeze (2026-11-29: gene `freeze` off/on; 0.9 s freeze 0.6 s before the loudest moment, audio silent, skipped when the peak is in the first 2 s or under 6 dB over the median)
- [x] Progress bar along the bottom (keeps people watching to the end) (2026-12-06: gene `progress` off/on; yellow 14 px bar on a dark track at y=1600, under the low caption row and above the Reels/Shorts bottom UI)
- [ ] Caption style variants: yellow pop word vs white-on-black box vs green highlight
- [ ] Sound effect hits (whoosh on the hook, record scratch on the payoff) from a small royalty-free pack
- [ ] Hook that changes at the payoff (first line for 3 s, second line "HE ACTUALLY DID IT" after)
- [ ] Split ratio variants for the cam layout (35/65 vs 40/60 vs 30/70)
- [ ] Short ElevenLabs voice intro in David's narration voice ("Watch what xQc does here")
- [ ] Loop-friendly ending: cut so the last frame flows back into the first
- [ ] Auto-detect the facecam border edges (median-of-frames edge map) for tighter webcam crops

## Picking clips
- [ ] Chat-spike score: download the VOD chat around the clip and weight clips where chat exploded
- [ ] Penalise clips whose first 2 seconds are silent
- [ ] Prefer clips whose title matches a hot topic from the trend radar more aggressively once there are 30+ scored posts
- [ ] Kick clips (Adin Ross, N3on and other Kick-only GTA streamers)

## Trends
- [ ] Track which hook words appear in the top Shorts each day and feed the 5 most common to the hook writer
- [ ] Watch TikTok GTA 6 trending sounds and note them in LEARNING.md for manual use
- [ ] Spot repeated moments across many streamers (same mission / same NPC) and make "every streamer reacts" compilations of 3 credited 8-second reactions

## Parked by David (Nov 19) - do later
- [ ] TikTok for Ringbreak + music sound campaigns ($0.50-2/1K) on the physics loops
- [ ] Facebook Reels via Repurpose
- [ ] Earnings per campaign per clip -> post more of what pays
- [ ] 8-10 posts/day once clip supply holds
- [ ] Burned-in subtitles on every clip
- [ ] Daily health check (failed uploads, empty queue, expired logins)
- [ ] Weekly: drop weakest campaigns, give slots to best
