# Uploading in YouTube Studio

Use Claude in Chrome (`mcp__claude-in-chrome__*`), because the user is signed in there. Load the tools in one ToolSearch: browser_batch, computer, file_upload, find, get_page_text, navigate, tabs_close_mcp, tabs_context_mcp, list_connected_browsers, select_browser.

Element refs and screen positions change on every page load. Find them again each time and take a screenshot before clicking by position.

## Open the right channel

- The channel name and ID are in `channel.md`.
- URL: `https://studio.youtube.com/channel/<ID>` (open with `newTab: true`)
- More than one Chrome profile may be connected, and their display names ("Browser 1", "Browser 2") change. Once the right one is known, save its deviceId in `channel.md`.
- A "no permission" page means the wrong profile. Try `select_browser` with another one. If none works, ask the user to open Chrome with the channel's account.
- Check that the page shows the right channel name before uploading.

## For each video

1. Click "Upload videos", then `find` "hidden file input". Don't click "Select files": it opens a window you can't use.
2. `file_upload` with the absolute path. The limit is 10 MB per call, so use the `_upload.mp4` copy if `finish.py` made one. Wait about 8 seconds.
3. **Title**: click the box, ctrl+a, type.
4. **Description**: click the box and type it as one paragraph, ending with the hashtags and a space. Then click the empty area beside the "Details" heading to close the hashtag suggestions.
   **Never press Escape in this dialog.** It closes the upload and leaves a draft. If that happens, open the draft from the Content page and continue; don't upload again.
5. **Audience**: "Yes, it's Made for Kids". The channel is for children, so this is legally required (COPPA).
6. **Show advanced settings**, then **AI use: No**. This is right for these cartoons with synthesized backing music. Studio asks about realistic people, events or scenes, and AI music as the main focus. If a video ever has those, answer truthfully.
7. **Tags**: type them separated by commas, with a comma at the end.
8. Take a screenshot. A red mark on Details usually means the title is over 100 characters.
9. Click the **Visibility** tab and expand **Schedule** (the arrow at the right).
10. **Date**: it defaults to **tomorrow**. Click it and pick the day from the calendar, even when you think it is right. The calendar can open above or below the field.
11. **Time**: click the field, `find` the option such as "19:30", `scroll_to` it and click it. Typing a time doesn't work. The list has 15-minute steps in 24-hour format, in the time zone Studio shows. "Select a time in the future" goes away once a later time is chosen.
12. Leave "Set as Premiere" off.
13. Take a screenshot and check the title, date and time, **then** click **Schedule**.
14. Wait for the "Video scheduled" dialog, note the link, and click Close. Saving can take over 6 seconds. Don't leave the page until the dialog appears.

## Check

- Long videos: `.../channel/<ID>/videos/upload`. Shorts: `.../channel/<ID>/videos/short`. Wait about 6 seconds, then `get_page_text`.
- The list shows the date but not the time. If the "Video scheduled" dialog was missed, open `https://studio.youtube.com/video/<VIDEO_ID>/edit` and open Visibility to see the time. Don't save anything there.
- The Shorts list sometimes stays empty. Use the video's edit page instead.
- "Comments disabled" and "Notifications disabled" are normal for Made for Kids videos.
- Copyright checks take about 10 minutes and may still be running. Tell the user. If a claim appears, report it and let the user decide; don't file a dispute yourself.

Close the tab with `tabs_close_mcp` when finished.
