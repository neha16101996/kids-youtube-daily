---
name: kids-youtube-daily
description: Make and schedule daily videos for a kids' learning YouTube channel - one long video plus one Short with cute cartoon fruit characters, drawn and voiced by Python on Windows, then uploaded and scheduled in YouTube Studio through Chrome. Use whenever the user asks to create, upload, post or schedule kids' videos for today, tomorrow or several days ("schedule today's videos", "make tomorrow's post", "make this week's videos"), or wants to run a daily kids' YouTube channel.
---

# Kids' YouTube daily videos

Each day gets two videos: a **long video** (16:9, 1-2 min) that teaches something, and a **Short** (9:16, about 30 s) that is a quick game. They are drawn and voiced by Python scripts, then scheduled in YouTube Studio.

Reply in simple words; many channel owners are not technical.

## What the request allows

- "Schedule", "upload" or "post" for a day is the user's approval to schedule that day's two videos. Don't ask again.
- "Create" or "make" alone is not. Make the videos, show them, and ask once before scheduling.
- Never publish immediately, delete or change existing videos, or schedule extra days unless asked.
- Never type a password or code. If Studio shows a sign-in page, ask the user to sign in.

## 1. Set up

```powershell
& "$HOME\.claude\skills\kids-youtube-daily\scripts\setup.ps1"
```

This creates the work folder `~\KidsVideos` (or updates it without overwriting anything) and checks Python packages and the voice. If the user keeps the work elsewhere, pass `-Path`. Run everything below from that folder.

Then find out:
- **The channel**: read `channel.md`. If it still has blanks, ask the user for the channel name and posting times, get the channel ID from the Studio address, and save them there.
- **The real date and time** (`Get-Date`). Sessions can stay open for days.
- **What was already made**: read `history.md`, and compare it with Studio's Content page when you get there. Studio is the truth. If the target day already has videos, tell the user instead of adding duplicates.

## 2. Choose topics

- Pick topics that are not in `history.md`, or a clear next step (numbers 1-6, then 1-10; Part 2 of a quiz).
- Look for a festival or season within about a week in the audience's country and use it: people search for it then.
- Make the Short and the long video differ in format, and vary the format from the day before.
- Use only the bundled synthesized music and original words. Even a public-domain rhyme (Twinkle Twinkle) got a Content ID claim.

## 3. Make the videos

Start from the closest existing script and copy it to the next number. Don't edit old ones.

| Script | Format |
|---|---|
| `video13_xmas_words.py`, `video7_fruits.py`, `video3_colors.py` | Long: 6 words, "Can you say...?", recap |
| `video11_count10.py`, `video9_numbers.py` | Long: counting with number badges |
| `video5_shapes.py` | Long: shapes |
| `video14_xmas_guess.py`, `video8_guess2.py` | Short: guess the shadow, 3 rounds |
| `video10_different2.py` | Short: find the different one |
| `video12_howmany.py` | Short: how many can you count |

Characters are in `fruitkit.py` (apple, orange, banana, strawberry, pear, blueberry, grapes, star) and `xmaskit.py` (tree, bell, gift, snowman, candy, or any fruit with `+hat`). For a new theme, write a similar kit file and look at a character sheet before using it.

1. Write the voice lines in `lines/<name>.txt`, one clip per line. The script uses clips by line number, so the count and order must match its timeline.
2. `.\voice_lines.ps1 -Name <name>`
3. Set the script's voice name, output path (`output/NN_Title.mp4`), rounds, colours and `build/vNN_*.png` preview names. Then run it. The two videos can render at the same time.
4. `python finish.py output/NN_Title.mp4` for each. It writes a contact sheet to `build/` and, if the file is too big for the browser upload, a smaller `_upload.mp4` copy.
5. **Look at the contact sheet and the preview frames.** Fix and re-render when something is wrong. Problems seen before:
   - A character the same colour as its background or splash (blue gift on blue), or a red SUBSCRIBE button on red.
   - Dull grey backgrounds from mixing two colours.
   - Text overlapping characters or running off the edge. Long words need a smaller size.
   - Countdown digits in a counting game, which mislead children. Use shrinking dots there.
   - Endings that still use the old script's characters.

You can't hear the audio, so say so at the end and ask the user to play each video once.

## 4. Write the upload details

Save `UPLOAD_DETAILS_<YYYY-MM-DD>.md` in the style of `UPLOAD_DETAILS_EXAMPLE.md`: time, file, title, description and tags for both videos.

- Titles: **100 characters at most**, main search words first, 1-3 emoji. Shorts end with `#shorts`.
- Tags: 8-10, including the channel name.
- The description must match what is really in the video.

## 5. Times

Use the times in `channel.md`. If there are none, use these, in the user's local time:

| Day | Short | Long video |
|---|---|---|
| Mon-Fri | 5:00 PM | 6:00 PM |
| Sat-Sun | 10:00 AM | 11:00 AM |

If a slot has passed or is under 45 minutes away, use the next sensible evening times an hour apart (for example 7:30 and 8:30 PM) and tell the user. If it is too late today, offer tomorrow.

## 6. Upload and schedule

Read `references/studio-upload.md` and follow it, the Short first and then the long video. It covers choosing the right Chrome profile and Studio's traps.

## 7. Check and finish

Confirm that both videos show **Scheduled** with the right date and time. Report only what you saw. Then add both to `history.md`, close the tab you opened, and tell the user:

- a table with time, title and link
- one line about each video
- Made for Kids = Yes and AI use = No
- anything not confirmed: copyright checks still running, audio not listened to
- links to the files

For several days at once, make and check all the videos first, then upload day by day. If days were missed, mention it and offer to make a few days together.
