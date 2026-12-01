# Status

## Week of 2026-11-30 (research)
Today's 7:23 outlier scan had not landed by 07:45 (latest data is the 2026-11-24 scan). That scan: 100 outliers across 20 channels (59 new, 30 dropped off); median winning compilation 15:51. New this week: GTA 6 story/ending scenes (AFGuidesHD Rocco ending 33.7x, Sirloin Mandy cutscenes 29.8x, Shirrako best ending 17.4x), Onespot Gaming GTA 6 VS comparisons (22.6x, 18.8x), TmarTn2 'Stealing a Jet From the Military Base' 24.4x (11M views), JoblessGarrett money/robbery guides. Dropped: Sirloin first-look/scene videos, King Crane GTA 5 mysteries, Spider-Man jump compilations, older walkthrough part 1s. THUMBNAILS.md rewritten: little or no text (numbers when there is), one bright subject, GTA 6 first in the title.

Daily episodes and weekly research notes. Newest at the bottom.


2026-11-19 episode review (07:45 Tucson): STOPPED - no episode/2026-11-19/plan.json. The scheduled `daily episode` workflow (cron 13:07 UTC) never ran today; no run appears in Actions as of 14:46 UTC (GitHub schedules also skipped most `fetch clips` slots overnight). Nothing approved or uploaded. Fix: run `daily episode` manually (workflow_dispatch) and re-run the review.
- 2026-11-18 episode #1 "GTA 6 Best Clips of the Day #1 (test)" https://youtu.be/L7cnJf-Ge0k (18 clips, 10:49, thumbnail FAILED (HTTP Error 403: Forbidden) - verify the channel phone number in YouTube Studio)
- 2026-11-20 episode #3 "xQc, CaseOh & Kai Cenat's Wildest GTA 6 Moments" https://youtu.be/tQmNKMMmtqQ (10 clips, 5:03, thumbnail thumb_B.jpg)
- 2026-11-21 episode #5 "Lacy Got Sent Flying in GTA 6" https://youtu.be/oFHQY_Jby6g (5 clips, 3:40, thumbnail thumb_A.jpg)
- 2026-11-22 episode #7 "Jynxzi Plowed Through a GTA 6 Police Roadblock" https://youtu.be/AaLCI9ao5cs (7 clips, 3:57, thumbnail thumb_A.jpg)
- 2026-11-23 episode #9 "IShowSpeed Found an Alien in GTA 6" https://youtu.be/VjRNakK0534 (3 clips, 1:12, thumbnail thumb_A.jpg)
- 2026-11-24 episode #11 "IShowSpeed Shot Down a GTA 6 Helicopter From a Boat" https://youtu.be/TMEUFoBRnrs (4 clips, 2:24, thumbnail thumb_B.jpg)
- 2026-11-25 episode #13 "Hasan Jumped Off a Roof in GTA 6... It Went Wrong" https://youtu.be/YU0rhHDlSt4 (6 clips, 3:01, thumbnail thumb_B.jpg)
- 2026-11-26 episode #15 "Fighter Jets Hunted TheBurntPeanut in GTA 6" https://youtu.be/Wa5acWPb3Ec (4 clips, 1:50, thumbnail thumb_A.jpg)
- 2026-11-27 episode #17 "Jynxzi Started a Rooftop Brawl in GTA 6" https://youtu.be/wBizv6Vz7M4 (2 clips, 1:20, thumbnail thumb_C.jpg)
2026-11-27 review: the 6:07 daily episode cron skipped; build requested by the review run at 14:47 UTC. Thin day: only 6 candidate clips, 4 dropped (2 ohnePixel PS5-menu dead air, Hasan story-mission dialogue, ohnePixel bathroom-following clip), so the episode is 2 clips / 1:20. Gauntlet NO (handle over facecam, 2 clips) -> fixed handle -> YES round 2.
2026-11-28 episode review (07:45 Tucson): STOPPED - no episode today. The 6:07 `daily episode` cron skipped again (no scheduled run in Actions); the review run requested a build at 14:47 UTC (episode/requests/2026-11-28-auto.json) and it failed: "only 4 usable clips today, not enough for an episode" (build.py needs 6). No plan.json, so no labels, gauntlet, approval or upload. Retrying will not help until more clips are fetched.
- 2026-11-29 episode #19 "NickEh30 Threw a Stranger Off a Bridge in GTA 6" https://youtu.be/nLGETiKjSEQ (3 clips, 1:29, thumbnail thumb_A.jpg)
2026-11-29 review: the 6:07 daily episode cron skipped again; build requested by the review run at 14:52 UTC. Thin day: 10 clips built, 7 dropped (5 ohnePixel non-GTA - GPU shopping, Krillion word game x3 incl. a 'soft-k-word' clip, YouTube homepage; Nick story mission 'kills Omar'; Nick's 3rd clip, the dark campfire, for the 2-per-streamer rule), so the episode is 3 clips / 1:29. Thumbnails re-cut from the video with no facecam or HUD. Gauntlet YES round 1 (minor faults only).
2026-11-30 review: the 6:07 daily episode cron skipped again; build requested by the review run at 14:46 UTC. Thin day: 11 clips built, 8 dropped (ohnePixel trivia game + car-customization menu, 3 story missions/briefings, ohnePixel 'gooner heaven', Nick credits/ending talk, Nick's 3rd clip), so the episode is 3 clips / 2:16. Thumbnails re-cut from the video with no facecam, HUD, blood or bodies. Gauntlet YES round 1 (minor faults only).
- 2026-11-30 episode #21 "GTA 6: NickEh30 Stole a Buggy... Bad Idea" https://youtu.be/fcx2HUONoj8 (3 clips, 2:16, thumbnail thumb_A.jpg)
2026-12-01 review: the 6:07 daily episode cron skipped again; build requested by the review run at 14:44 UTC. 8 clips built, 4 dropped (Lily 'Home Sweet Home' story mission + map dead air, ohnePixel strip club with nudity, ohnePixel watch-menu dead air, ohnePixel yacht-party jet-ski clip with suggestive NPC dialogue / 3rd ohnePixel clip), so the episode is 4 clips / 2:04. Gauntlet NO round 1 (ragdolls in thumbs A/B, thumb C crop) -> thumbnails re-cut + clip 3 relabelled -> YES round 2.
- 2026-12-01 episode #23 "GTA 6 Bike Crashes Are Brutal" https://youtu.be/GHOHnkP-WOQ (4 clips, 2:04, thumbnail thumb_A.jpg)
