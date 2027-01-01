# Bingie Experience for Kodi 22 Piers

**Version 2.1.0.17 beta** is an unpublished build (`skin.bingie-2.1.0.17.zip`). The install links below point to the current release.

An independently maintained fork of the Netflix-style **Bingie** skin for Kodi, with improvements to everyday TV navigation, trailer previews and playback.

Built on [Matke's Bingie](https://github.com/matke-84/skin.bingie) and [BigMoco's fork](https://github.com/Bigmoco/skin.bingie). Their history, attribution and GPL v2 license are preserved.

**Version 2.1.0.16 beta** · [Kodi File Manager source](https://glasgowm148.github.io/skin.bingie/) · [Install](#install) · [Release notes](https://github.com/glasgowm148/skin.bingie/releases/tag/v2.1.0.16) · [Piers builds](https://github.com/glasgowm148/skin.bingie/actions/workflows/validate.yml?query=branch%3Apiers) · [Compatibility issue](https://github.com/glasgowm148/skin.bingie/issues/1) · [Changelog](CHANGELOG.md)

Use this branch with **Kodi 22 and Skin Shortcuts 3.0.6 or later in the 3.x series**. For Kodi 21 and Skin Shortcuts v2, stay on [main](https://github.com/glasgowm148/skin.bingie/tree/main).

**Back up each profile before testing.** Version 3 uses a new layout format. Your old menu XML, widget assignments and per-row settings do not import automatically. Piers starts with Bingie's defaults. See [testing and rollback](docs/piers.md) before switching a shared installation.

**[Set up Home, search and watch history](https://github.com/glasgowm148/skin.bingie/blob/main/docs/getting-started.md)** · Replace a preset row with a folder from your video add-on. Includes screenshots and a setup prompt for an AI assistant.

## What we've added

**[Open TV show information](docs/piers.md#open-tv-show-information)** · New profiles open the show overview first in TMDb Bingie Helper. Updates keep your current behaviour. You can change it in **Skin settings → Video info dialog**.

**[Sort the poster grid](docs/piers.md#sort-a-poster-grid)** — Open **View more** and press **Up** from the top row. Choose **Highest rated** in the menu on the left. **Sort all** ranks the full list. **Sort page** only changes the current page.

[My List](docs/piers.md#my-list) keeps the grid for a single widget. For separate movie and TV watchlists, open **Skin settings → Configure shortcuts → Customize my list hub → Add**.

These improvements work with the normal Bingie dependencies:

- **Playback-safe previews.** Moving focus or leaving a hub stops only a trailer preview started by the skin, preserving videos you started yourself. Previews wait while ordinary media is playing or paused.
- **Pause and information fixes.** Automatically opened pause information closes when playback resumes. Deliberately opened information stays open; opening cast or crew from the pause screen preserves playback.
- **Crew recommendations.** Director, creator and writer rows wait for a valid person ID. Episodes no longer request director results from unrelated information tabs.
- **Episode and season navigation improvements.** Revised views, focus behavior and information presentation.
- **Widget and artwork refinements.** Layout and artwork-loading adjustments. Automatic Home rebuilds wait for idle playback. Saving menu edits rebuilds the changed layout.
- **BigMoco's keyboard layout**, retained alongside reviewed Matke updates.
- **Movie and TV title suggestions.** The Bingie search screen uses TMDb Bingie Helper's movie/TV results for autocomplete, replacing unrelated Google web suggestions. Selecting a suggestion fills its title into search. The general virtual keyboard retains its own Autocompletion settings.

- **Native voice-search action.** An optional Search by voice button sits above the search keyboard. Speech feedback and private on-TV setup come from the separate Android voice app; recognized words return to the same Bingie results. Typed search remains available.
- **Remembered searches.** Optional, profile-local recent searches from Kodi Manager appear above title suggestions.
- **Configurable channel rows and family mode.** Choose your own PVR groups per profile. Family mode hides unrestricted channel/history rows and leaves unconfigured rows empty; profile names never change behavior implicitly.

Optional Experience controls support compatible companion add-ons:

| Addition | Requirement |
| --- | --- |
| Add/Remove Watchlist controls, `+` indicator, Browse Show and rating actions | POV with the companion `manager_*` routes; ordinary POV does not provide them |
| Integrated Live TV guide and day navigation | [Bingie Companion](https://github.com/glasgowm148/bingie-companion) or an existing compatible navigation helper; configured PVR |
| Voice search button | Bingie Companion, its separate Android voice app, and Kodi Manager 0.7.43+ with **Enable writes** on |
| Combined Continue Watching widget | Bingie Companion, with video-folder sources explicitly configured per profile |
| Profile controls and existing switch-progress overlay | Compatible navigation helper; unsupported Kodi 22 direct switches are refused |
| Keep waiting / Try another stream prompt | Playback-recovery add-on supplying the documented window properties |

Companion actions **default off** and preserve standard controls when integrations are unavailable. Family mode and custom rows are explicit per-profile settings; family mode never falls back to unrestricted rows. The recovery prompt stays dormant without its integration. **Companions install separately from the skin.** Reusable voice/navigation/widget packages are in [Bingie Companion](https://github.com/glasgowm148/bingie-companion); provider/account patches and Android relaunch configuration are not included. Their skin-side contracts are in [Optional integrations](docs/integrations.md); installing an add-on with the right name alone does not supply them.

![Experience options with unavailable companion integrations disabled](docs/screenshots/experience-options.png)

*Generic Kodi 21 CI screenshot with stubbed Bingie helpers; no personal library or household configuration.*

## Install

The Piers repository is opt-in and includes prereleases. Its skin replaces any existing `skin.bingie` installation. [Back up each profile](docs/piers.md#before-installing) before installing it.

1. Open **Settings → File manager → Add source → None**. Enter `https://glasgowm148.github.io/skin.bingie/` and name it **Bingie**.
2. Open **Add-ons → Install from zip file → Bingie → kodi-22-beta**. Choose [repository.bingie.experience.beta-1.0.0.zip](https://glasgowm148.github.io/skin.bingie/kodi-22-beta/repository.bingie.experience.beta-1.0.0.zip). If prompted, enable **Unknown sources** for this step.
3. Choose **Install from repository → Bingie Experience Beta Repository → Look and feel → Skin → Bingie Experience → Install**. Accept the dependencies and let the first menu build finish.
4. If Kodi stays on the old skin, choose **Settings → Interface → Skin → Bingie Experience** and confirm **Yes**. To skip library setup, choose **Keep my current settings**, then **Get started with Bingie**.
5. For an existing Bingie installation, open **Versions** on the skin's add-on screen and select the beta repository. Leave **Auto-update** enabled and allow automatic updates in Kodi's add-on settings.

Keep the official Kodi Piers repository enabled for Skin Shortcuts 3.0.6 or later. Both the repository and standalone ZIP accept Kodi’s official Studio Icons and AutoCompletion packages. The repository includes [TMDb Bingie Helper 1.0.3.3](https://github.com/glasgowm148/bingie-companion/releases/tag/tmdb-helper-v1.0.3.3). This updates the shared helper for all skins. Four unchanged helpers come directly from [Matke's repository](https://github.com/matke-84/repository.bingie). If a dependency download times out, use **Check for updates** in the add-on browser and retry the installation.

**Optional extras.** Open [Skin settings → Companion setup](docs/piers.md#optional-companions) to install Bingie Companion, Kodi Manager or both from the same source. You can skip this step. For [Android voice search](https://glasgowm148.github.io/skin.bingie/voice/), scan the QR code and install the separate TV app through Android.

For a manual install, use [`skin.bingie-2.1.0.16.zip`](https://github.com/glasgowm148/skin.bingie/releases/download/v2.1.0.16/skin.bingie-2.1.0.16.zip). The ZIP matches the repository build. It needs the Bingie helpers already installed or available from a repository. Use the beta repository for a fresh install or automatic updates.

To roll back, switch to Estuary, restore the compatible skin and Skin Shortcuts versions, then restore each saved layout. See the [rollback steps](docs/piers.md#rollback).

## Compatibility and testing

- This branch requires the Kodi 22 Piers skin API (xbmc.gui 5.18.0) to keep this build off Omega installations. The new menu integration requires Skin Shortcuts v3.
- CI checks references, playback guards, stock fallbacks, reproducible ZIPs and menu generation with the official v3 add-on. The Kodi 22 render job runs the setup wizard, local media, widget edits and a restart in a disposable Linux profile. It verifies the real Piers and Bingie packages against [pinned checksums](tests/piers-packages.json) and blocks external network requests during playback.
- The [CoreELEC checklist](docs/piers.md) covers the remote, menu editing, playback and real content. [Beta acceptance](docs/beta-acceptance.md) covers voice, integrations and rollback.
- On NVIDIA Shield TV with Kodi 22 RC1 and Skin Shortcuts 3.0.6, the 2.1.0.7 beta passed setup, Android D-pad navigation, live widget editing, restart, local playback and damaged-menu recovery in an isolated installation. We verified the category artwork fix separately on the same device. CoreELEC and live providers still need testing.
- Family mode is enabled per profile. Choose suitable PVR groups for that profile. Missing configurations remain empty. This UI filter does not replace profile locks or backend access controls.

Both tracked upstream `omega` branches were fully merged on 2026-10-12: Matke `9f1c6eb` and BigMoco `c960cbb`. [UPSTREAM_BASE](UPSTREAM_BASE) records revisions; [upstream maintenance](docs/upstream.md) describes future reviews.

## Build and contribute

Python 3.9+; the build and unittest suite need no third-party packages:

```sh
python scripts/check_skin.py
python -m unittest discover -s tests -q
python scripts/build_skin.py
```

To run the additional integration check with Python 3.12, use `python scripts/check_piers.py --download`. It verifies the official Skin Shortcuts ZIP against a pinned SHA-256 digest and uses a disposable profile. An existing ZIP can be supplied with `--archive PATH`.

The installable ZIP and SHA-256 file go into `dist/`. Development tools, screenshots, user profiles and generated Skin Shortcuts menus are excluded. Checks reject private LAN addresses, emails and URL credentials in shipped text.

Builds are reproducible: the ZIP entries are sorted and use a fixed timestamp. To verify an artifact before installing it, run `shasum -a 256 -c skin.bingie-2.1.0.16.zip.sha256` from `dist/`. `build_skin.py` refuses to overwrite an existing version with different bytes, so bump `addon.xml` before rebuilding a changed release.

Bug reports should include Kodi/device/skin versions, enabled Experience options, reproduction steps and relevant redacted logs. Pull requests are welcome: retain credits, keep integrations optional with stock fallbacks, and run the checks. Provider/account and Android patches belong in separate projects.

## Credits and license

Bingie by **Matke**, with **BigMoco's** modifications and this fork maintained by **glasgowm148**. Independent community fork. **GPL v2.0**: [LICENSE](LICENSE). [Original README](README.upstream.md).
