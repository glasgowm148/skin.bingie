# Changes

## 2.1.0.19 beta for Kodi 22 Piers

- New profiles get **Streaming Networks** under **Shows**. Existing users can turn it on in **Skin settings → Configure shortcuts**. The 12 local logos open public lists through TMDb Bingie Helper.
- New profiles start with poster rows, ratings and studio logos, with Spotlight off. Home shows new releases first when there is no Kodi video library.
- With Trakt connected in TMDb Bingie Helper, new online profiles get progress, watchlists, recommendations and history. Turn personal rows off in **Configure shortcuts** to use public rows alone.

## 2.1.0.18 beta for Kodi 22 Piers

- In **Bingie Poster**, press **Left** from the first column and turn on **Hide sort button**. The header has its own switch. You can still sort from the side menu.
- With [TMDb Bingie Helper 1.0.3.4](https://github.com/glasgowm148/bingie-companion/releases/tag/tmdb-helper-v1.0.3.4), selecting a TV show after **Next page** on Home follows your TV information setting, including in a sorted grid.

## 2.1.0.17 beta for Kodi 22 Piers

- Open **Skin settings → Companion setup** to install Bingie Companion, Kodi Manager or both from the Bingie repository. The skin still works on its own.
- Scan the on-screen QR code for the signed Android voice app and setup instructions. Android handles the app install and microphone permission.

## 2.1.0.16 beta for Kodi 22 Piers

- New Bingie profiles open TV show information on the first click in TMDb Bingie Helper. Existing profiles keep their current behaviour, even if you’ve never touched the switch.
- To go straight to seasons, turn off **Skin settings → Video info dialog → Open TV show information in TMDb Bingie Helper**.

## 2.1.0.15 beta for Kodi 22 Piers

- Turn on **Skin settings → Video info dialog → Open TV show information in TMDb Bingie Helper** to see a series overview with one click. Choose **More Episodes** to browse seasons and episodes.
- If Trakt has no next episode, the info screen now prepares only the first episode for its Play button. Opening a season still shows the whole list.
- Requires [TMDb Bingie Helper 1.0.3.3](https://github.com/glasgowm148/bingie-companion/releases/tag/tmdb-helper-v1.0.3.3). The option is off by default. It leaves Home widgets and movie and episode actions unchanged.

## 2.1.0.14 beta for Kodi 22 Piers

- The sort button now sits above the first poster. Press **Up** from the top row to open the options directly below it. IMDb and other ratings stay visible on the right.
- The list name sits beside the button. In Kodi library folders, the direction control sits between them.

## 2.1.0.13 beta for Kodi 22 Piers

- In **View more**, press **Up** and choose **Highest rated** to start with the best-rated titles from the entire list. **Sort all** works with Trakt Popular, Trending, watchlists, collections, curated lists and TMDb Discover in [TMDb Bingie Helper 1.0.3.1](https://github.com/glasgowm148/bingie-companion/releases/tag/tmdb-helper-v1.0.3.1).
- See the source’s score above the posters. Change the sort to start at page one, or choose **Original order** to restore the feed. Home widgets keep their order. **Sort page** remains available for folders that only provide one page at a time.

## 2.1.0.12 beta for Kodi 22 Piers

- Choose an order above the movie or TV posters. Press **Up** from the first row. Kodi libraries keep their usual sort methods and direction control.
- For add-ons that send a ranked page without sort choices, use **Sort page** to order the current results by title, year or rating. **Original order** restores the ranking. Popular keeps the chosen order as you go forward and back through the pages. Home rows and default views stay as configured.

## 2.1.0.11 beta for Kodi 22 Piers

- My List keeps its original grid with one widget. Add a second widget for separate horizontal rows. You can rename, reorder and delete rows in **Skin settings → Configure shortcuts → Customize my list hub**.
- Removing a row keeps the remaining widget’s source and display settings. Empty folders don’t block navigation to other rows. Choosing **None** clears the source and leaves the slot available in the editor.

## 2.1.0.10 beta for Kodi 22 Piers

- Fix remote navigation in **Skin settings → Home screen layout → Search**. With Bingie Companion enabled on Android, focus could get stuck between **Set up voice search** and **Enable option for a complete keyboard**.

## 2.1.0.9 beta for Kodi 22 Piers

- Let Home open if a missing audio output prevents the ten-second intro from ending. A 16-second timeout checks the exact bundled video path before stopping it.
- Accept Kodi’s official Studio Icons and AutoCompletion packages in the standalone ZIP. GitHub and the beta repository now serve the same skin ZIP.

## 2.1.0.8 beta for Kodi 22 Piers

- Only look up category artwork for category items. Returning from Movies to Home could make the hidden artwork list open the navigation flag `return` as a directory.

## 2.1.0.7 beta for Kodi 22 Piers

- Show headings above the matching rows in Movies, Shows, New & Popular, Music and custom hubs. Previously the first heading appeared below its posters.

## 2.1.0.6 beta for Kodi 22 Piers

- Keep mixed movie and TV rows in date order when using the local library. Preserve custom sorting.
- Check live widget toggles, the TV hub, native command choices and Recently Added order in the Piers tests.

## 2.1.0.5 beta for Kodi 22 Piers

- Fix missing episode and square search overlays, search focus and the limit shown for Play Something. Show the selected Spotlight name.
- Use the local My List tag with Bingie Widgets 1.0.1. Verify both fullscreen playback preferences.
- Offer the installable beta only after the Kodi run passes.

## 2.1.0.4 beta for Kodi 22 Piers

- Use Kodi conditions directly in the Home timer. Keep the menu build deferred while playing or switching profiles.
- Use native library rows with Bingie Widgets 1.0.1. Missing audio and subtitle streams could leave the default rows empty. Top rated and Watch it again replace the genre and similar suggestions on this version.

## 2.1.0.3 beta for Kodi 22 Piers

- Keep the intro off the setup screens. Run the menu check once Home becomes idle, even if playback was active on entry. Leaving settings no longer starts a second rebuild.
- Exercise the full set of dependencies, setup wizard, local library, paused playback and restart in an isolated Kodi 22 test.

## 2.1.0.2 beta for Kodi 22 Piers

- Keep Home and Settings available while the first menu builds. Show readable widget and search labels in the editor and correct the video OSD timeout label.
- Exercise moving a row, saving it and reopening the editor on a disposable Kodi 22 profile.

## 2.1.0.1 beta for Kodi 22 Piers

- Replace the v2 menu definitions and templates with Skin Shortcuts 3.0.6. Home rows, hub widgets, library and TMDb search, submenus and the power menu now use v3.
- Use native v3 controls for widget picking, layout, sort, limits, tags, restore and reset. Keep existing playback guards and optional companion fallbacks.
- Back up old layouts first. Skin Shortcuts v3 starts with new defaults and stores changes as per-profile JSON. See [Piers testing and rollback](docs/piers.md).
- Validate generated controls, edit round trips and damaged-file recovery with the official add-on. Run the render workflow on Kodi 22 with real Skin Shortcuts.

## Unreleased tooling

- Stream large media files and ZIP checksums during packaging.
- Stage and check each render dependency before installation. Limit both the time and bytes spent waiting for a Kodi reply, including interleaved notifications.

## 2.0.2.18 beta candidate — 2026-10-23

- Add an optional paused-playback Switch stream action when the provider exposes a source session.
- Decode split UTF-8 characters correctly in TCP JSON-RPC render replies.
- Document deterministic build and runtime-validation limits.

## 2.0.2.17 beta — 2026-10-17

- Search: with the voice button shown, the full keyboard is still reachable (Up from the voice button opens it when "full keyboard" is on), and during playback, when the voice button is disabled, Up from the keyboard opens the full keyboard again instead of doing nothing.
- Search no longer starts a Python interpreter every time it opens to refresh the voice status; Skin settings refreshes it when that label is focused.

## 2.0.2.16 beta — 2026-10-16

- Add an optional, remote-reachable Search by voice action and private helper setup integration. Typed search remains available.
- Support the separately released Bingie Companion for guide/day navigation; retain existing navigation-helper precedence.
- Replace implicit household profile/group names with explicit per-profile family mode and up to three chosen channel rows. Family mode never falls back to unrestricted channel/history rows.
- Guard the family season route on enabled Kodi Manager; do not fall back to an unfiltered provider route in family mode.
- Document reusable voice/navigation/Continue Watching companions, setup, privacy and runtime-validation limits. No household settings, provider defaults or credentials are packaged.

## 2.0.2.15 — 2026-10-16

- Voice search hint: more space between the opening message and the hint (they touched).

## 2.0.2.14 — 2026-10-16

- Voice search hint: the search screen can show a mic icon and "Or press the mic button on your remote and say what to search for" under the opening message, until you start typing. Off by default (the mic button only searches in Kodi with a voice search helper app installed); turn it on in Skin settings → Search ("Show the voice search hint"). Android only.

## 2.0.2.13 — 2026-10-16

- A search left open when Kodi quit no longer makes Kodi try to open the search term as a folder at the next start ("GetDirectory - Error getting …" in the log): the term is cleared before Home loads.

## 2.0.2.12 — 2026-10-15

- Picking a search suggestion keeps titles with commas whole ("Love, Death & Robots", a remembered "the office, us"); they were cut at the comma.
- Searches are no longer recorded when the search window closes (that also ran while Kodi quits, and re-recorded the previous search on every visit); moving into the results or picking a suggestion still records them.

## 2.0.2.11 — 2026-10-15

- Search remembers what you searched: with Kodi Manager installed, earlier searches matching what you type are listed first in the suggestions (tagged "recent"), and before typing the most recent ones are shown. Searches are recorded when you move into the results, pick a suggestion or leave the search screen. Turn it off in Skin settings → Search ("Disable search history").

## 2.0.2.10 — 2026-10-15

- Library and widget audio flags map Kodi 22's codec names (truehd_atmos, eac3_ddp_atmos, dtshd_ma_x, dts_es, aac_lc, pcm_dvd…) to the flag images the skin ships, as the player overlay already did; codec labels check Atmos and DTS:X before Dolby, TrueHD and DTS-HD.
- `check_skin.py` refuses audio flag textures built from the raw codec name.

## 2.0.2.9 — 2026-10-15

- Kodi 22: the OSD edit-list ranges use `Player.EditList` (`Player.Cutlist` was removed); audio flags and labels map Kodi 22's profile codec names (aac_lc, eac3_ddp_atmos, truehd_atmos, dts_es…).
- The always-false "Play from beginning" folder branch is removed (behaviour unchanged); `check_skin.py` reports labels Kodi 22 removed.

## 2.0.2.8 — 2026-10-15

- Fix conditions Kodi could never evaluate: the OSD age-rating badge and its colours now use TMDb Bingie Helper's rating property; the ISO "dvd" flag (`String.EmdsWith` typo); subtitle-language names; the TV-show "new episodes" sublabel and set years with the main menu open. Broken always-false terms are removed from the shared DB-type expressions (no behaviour change).
- The large watched indicator uses an existing font.
- `check_skin.py` flags unknown `String.*`/`Integer.*` functions and wrong argument counts.

## 2.0.2.7 — 2026-10-15

- Fix malformed conditions and paths that Kodi could not parse: crew/director/writer rows in the information dialog now close the dialog before opening the helper; the Spotlight TV/episode trailer condition (and its preview guard) parses; the version manager poster shows; the white studio footer logo path, the PVR channels OSD alarm and the cast-number setting label are well-formed; a stray `)` is removed from the Trakt watchlist path.
- Provider watchlist/rating actions no longer fall back to an episode's or season's own TMDb id as the show id.
- `check_skin.py` now rejects unbalanced brackets and parentheses in conditions, actions and labels; the render check reports Kodi condition-parser errors.

## 2.0.2.6 — 2026-10-13

- Director, creator and writer recommendations wait for a usable person ID instead of requesting an empty person from TMDb Bingie Helper.
- Episodes only request director recommendations when the director menu is selected; other information tabs no longer trigger that request.
- Person links pass the TMDb ID directly, removing the redundant empty search query. Writer recommendations retain their screenplay-first selection.
- Added route regression tests covering missing IDs, every supported person slot, media types, menu selection and writer fallback. Installed and tested on the reference Shield: missing-ID episode details, a valid director query, helper search, profile switching and local-video playback controls passed. A separate BBC-episode trailer lookup error remains outside this fix.

## 2.0.2.5 — 2026-10-12

- Bingie's search suggestions use TMDb Bingie Helper's movie/TV search instead of Google web autocomplete. The existing helper returns South Park first for `south` on the maintained Shield.
- Empty input retains static search categories without opening the helper's input dialog. Queries are URL-escaped, suggestion clicks fill the undecorated title, and paging is disabled.
- The general virtual keyboard keeps its existing Autocompletion provider setting. Installed on the reference Shield / Kodi 22 RC1: the native search screen displayed South Park first for `sout`, and empty input retained the search categories without opening an input dialog.

## 2.0.2.4 — 2026-10-12

- Prepare Bingie Experience for community distribution: rewritten README with the fork's additions, compatibility evidence, dependency installation, rollback and optional integration requirements.
- Add a generic Experience options screenshot from the Kodi 21 CI render; no household screenshots or layouts.
- Generalize the packaged-file privacy check to private LAN addresses, email addresses and URL credentials, with synthetic regression cases.
- Refresh add-on metadata and package version. Runtime skin XML is unchanged from 2.0.2.3, whose shipped files match the installation on the maintained NVIDIA Shield / Kodi 22 RC1 setup.
- Fetch and check Matke omega and BigMoco omega on 2026-10-12: no unmerged commits beyond the recorded revisions in UPSTREAM_BASE.

## 2.0.2.3

- Development only (no skin change): `docs/upstream.md` documents reviewing and merging upstream Bingie; `UPSTREAM_BASE` records the merged Matke (`9f1c6eb`) and BigMoco (`c960cbb`) revisions and `scripts/upstream_report.py` lists upstream commits missing from `main`, flagging files the fork also changed.
- Development only: a separate `render.yml` workflow screenshots the skin in a headless Kodi 21 (Flathub) and fails on new `kodi.log` skin errors; its latest run passed with stubbed Bingie dependencies.
- Moving focus, leaving a hub or pressing Back in a view no longer stops a YouTube, IPTV or other add-on stream you started; only auto-previews the skin started (tracked with `KM_PreviewActive`, cleared when video goes fullscreen) are stopped or replaced.
- Home no longer rebuilds the Skin Shortcuts menu while anything is playing; the next Home load with an idle player rebuilds it.
- Back from the information dialog's trailer viewer stops only the trailer, never live TV or library video; the startup splash only plays with an idle player.
- Validator rejects stops and plays in focus, load, unload and Back handlers (directly or via `AlarmClock`) without a preview or playback guard; only the fullscreen-exit stop, the trailer viewer and the boot window are allowlisted.
- CI runs the validator, pytest and unittest on Python 3.9, 3.10 and 3.12 and checks that two ZIP builds are byte-identical; actions are pinned by commit SHA with read-only permissions.

## 2.0.2.2

- Opening a cast or crew member from the auto-opened pause information no longer stops playback when "Stop playback when leaving fullscreen" is on.
- A profile named `Kids` never falls back to all-channel, recordings or Recently Watched PVR hub rows; it keeps the `Little Ones` and `Cartoons` group rows.
- Experience options explain that changes apply after a skin reload and offer an Apply button that is disabled during playback.
- After upgrading from the earlier patched overlay, enable all three Experience options in every profile (see docs/integrations.md).
- Validator requires the preview guard ANDed at the top level and scans every shipped folder for household identifiers.
- Builds refuse to overwrite an existing release ZIP of the same version with different contents.

## 2.0.2.1

- Allow enabled integrations to be turned off after their dependency is removed.
- Auto-preview trailers no longer start while a paused or recognised video, live TV or music is playing; only an idle player or another preview is replaced.
- Dismissing the stream-recovery prompt with Back keeps it closed for that session instead of reopening immediately.
- Restore the stock PVR hub rows by default; the household channel-group rows now follow the Live TV Experience option.
- Show the context-menu Trakt/Favourites hint only when provider actions are enabled.
- Validator also checks variables, expressions, skin strings, fonts, custom windows and packed textures.
- Reject symlinked, hidden and private runtime artifacts during packaging; failed builds preserve the previous ZIP.

- Preserve BigMoco history and keyboard layout; merge reviewed Matke omega updates.
- Import skin navigation, watchlist icons, ratings controls, episode/season view, pause-overlay, guide, profile-switch overlay and stream-recovery presentation changes.
- Make patched provider, custom guide and direct-switch integrations opt-in with standard Bingie fallbacks.
- Add Experience options to Configure Skin; guard BBC helper actions when absent.
- Normalize malformed XML comments/entity escaping inherited from upstream for validation.
- Add XML/include checks, fallback regression tests and a deterministic skin ZIP builder.

The 2.0.2.3 runtime is installed on the maintained Shield / Kodi 22 RC1 setup. Headless Kodi 21 rendering and source tests cover additional default/fallback paths; they do not establish compatibility with every device or add-on combination. No credentials, personal layout data or add-on/account patches are bundled.
