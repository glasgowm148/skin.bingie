# Bingie Experience

**Version 2.0.2.29 beta** is an unpublished build (`skin.bingie-2.0.2.29.zip`). The install links below point to the current release.

An independently maintained fork of the Netflix-style **Bingie** skin for Kodi, with improvements to everyday TV navigation, trailer previews and playback.

Built on [Matke's Bingie](https://github.com/matke-84/skin.bingie) and [BigMoco's fork](https://github.com/Bigmoco/skin.bingie). Their history, attribution and GPL v2 license are preserved.

**Kodi File Manager source** · [Install instructions](#install) · [Releases](https://github.com/glasgowm148/skin.bingie/releases) · [Issues](https://github.com/glasgowm148/skin.bingie/issues)

```text
https://glasgowm148.github.io/skin.bingie/
```

| Kodi version | Choose in File Manager | Original GitHub ZIP |
| --- | --- | --- |
| 21 Omega | [repository.bingie.experience-1.0.0.zip](https://glasgowm148.github.io/skin.bingie/repository.bingie.experience-1.0.0.zip) | [2.0.2.28 stable](https://github.com/glasgowm148/skin.bingie/releases/download/v2.0.2.28/skin.bingie-2.0.2.28.zip) |
| 22 Piers | Open [kodi-22-beta](https://glasgowm148.github.io/skin.bingie/kodi-22-beta/) and select the beta repository ZIP | [2.1.0.16 beta](https://github.com/glasgowm148/skin.bingie/releases/download/v2.1.0.16/skin.bingie-2.1.0.16.zip) |

Use the repository for a fresh install or automatic updates. The skin ZIP alone requires the Bingie helpers to be installed or available from a repository. GitHub’s **Source code** ZIP is for developers. **Back up your layout before switching from another Bingie fork.** [Kodi 22 uses a new menu format](https://github.com/glasgowm148/skin.bingie/blob/piers/docs/piers.md#before-installing).

**[Set up Home, search and watch history](docs/getting-started.md)** · Replace a preset row with a folder from your video add-on. Includes screenshots and a setup prompt for an AI assistant.

## What we've added

**[Open TV show information](docs/getting-started.md#open-tv-show-information)** · New profiles open the show overview first in TMDb Bingie Helper. Updates keep your current behaviour. You can change it in **Skin settings → Video info dialog**.

**[Sort the poster grid](docs/getting-started.md#sort-a-poster-grid)** — Open **View more** and press **Up** from the top row. Choose **Highest rated** in the menu on the left. **Sort all** ranks the full list. **Sort page** only changes the current page.

[My List](docs/getting-started.md#my-list) keeps the grid for a single widget. For separate movie and TV watchlists, open **Skin settings → Configure shortcuts → Customize my list hub → Add**. [2.0.2.28 release notes](https://github.com/glasgowm148/skin.bingie/releases/tag/v2.0.2.28) · [Full changelog](CHANGELOG.md)

- **Playback-safe previews.** Moving focus or leaving a hub stops only a trailer preview started by the skin, preserving videos you started yourself. Previews wait while ordinary media is playing or paused.
- **Pause and information fixes.** Automatically opened pause information closes when playback resumes. Deliberately opened information stays open; opening cast or crew from the pause screen preserves playback.
- **Crew recommendations.** Director, creator and writer rows wait for a valid person ID. Episodes no longer request director results from unrelated information tabs.
- **Episode and season navigation improvements.** Revised views, focus behavior and information presentation.
- **Widget and artwork refinements.** Layout and artwork-loading adjustments. Skin Shortcuts rebuilds wait until Home is opened with nothing playing.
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

This fork shares the `skin.bingie` ID with Matke's and BigMoco's versions. Installing it replaces your existing Bingie skin. Save your skin ZIP, settings and Skin Shortcuts data for each profile first. Skin Shortcuts v3 on Kodi 22 starts with fresh defaults.

1. In **Settings → File manager → Add source**, select **None**, enter `https://glasgowm148.github.io/skin.bingie/` and name it **Bingie**.
2. Open **Add-ons → Install from zip file → Bingie**. If prompted, enable **Unknown sources** for this step. You can turn it off once the repository is installed.
3. On **Kodi 21**, select `repository.bingie.experience-1.0.0.zip`. On **Kodi 22**, open `kodi-22-beta` and select `repository.bingie.experience.beta-1.0.0.zip`. Wait for the repository notification.
4. Choose **Install from repository → Bingie Experience Repository** (or **Bingie Experience Beta Repository** on Kodi 22) **→ Look and feel → Skin → Bingie Experience → Install**. Accept the dependencies. If prompted to switch skins, confirm.
5. If Kodi stays on the old skin, choose **Settings → Interface → Skin → Bingie Experience** and confirm **Yes**. To keep your settings and skip adding a library, choose **Keep my current settings**, then **Get started with Bingie**.
6. If you already have Bingie, use **Versions** on its add-on information screen to choose the build from the new repository. Keep **Auto-update** enabled for the skin and allow automatic updates under **Settings → System → Add-ons**. Kodi checks periodically. The Omega repository skips prereleases.

Keep Kodi's official repository enabled for Skin Shortcuts, Studio Icons and AutoCompletion. The repository includes [TMDb Bingie Helper 1.0.3.3](https://github.com/glasgowm148/bingie-companion/releases/tag/tmdb-helper-v1.0.3.3). This updates the shared helper for all skins. Four unchanged helpers come directly from [Matke's repository](https://github.com/matke-84/repository.bingie). No second File Manager source is needed. If a dependency download times out, use **Check for updates** in the add-on browser and retry the installation.

**Why do some versions end in `+repo.1`?** Older repository builds lowered two minimum dependency versions to accept Kodi’s official packages. The current Omega and Piers ZIPs already accept them and match the downloads on GitHub.

**Optional extras.** Open [Skin settings → Companion setup](docs/getting-started.md#optional-companions) to install Bingie Companion, Kodi Manager or both from the same source. You can skip this step. For [Android voice search](https://glasgowm148.github.io/skin.bingie/voice/), scan the QR code and install the separate TV app through Android.

The skin does not configure accounts, playlists, EPG services, providers or personal layouts.

To roll back, switch to Estuary, reinstall the previous Bingie ZIP and restore backed-up skin/Skin Shortcuts settings if needed. Reinstalling the skin alone does not restore a saved layout.

## Compatibility and testing

- Requires the **Kodi 21 / Omega skin API** (`xbmc.gui` 5.17.0) and dependencies in `addon.xml`.
- Reference NVIDIA Shield testing covered 2.0.2.16 (Android 11, Kodi 22 RC1), Kodi companion 0.1.1 and Android voice app 0.1.0. Checks covered native microphone focus/launch, permission cancellation preserving search text, Android setup, real channel groups, cancelled wizard preservation, guide opening, profile isolation and local-video controls. The original navigation coordinator and assistant were retained.
- Spoken recognition and physical-mic behavior still require a human voice test. Provider-specific resume/merge edge cases remain covered by source tests rather than TV acceptance; a separate BBC trailer lookup failed in earlier testing. See the [runtime observations](https://github.com/glasgowm148/bingie-companion/blob/main/docs/runtime-validation.md) for exact scope and limitations.
- Earlier testing of 2.0.2.5 on that Shield confirmed the search behavior: The native search screen displayed South Park first for `sout`; a read-only query through the installed helper also returned it first for `south`. Empty input showed the search categories without opening an input dialog.
- GitHub CI checks XML, includes, textures, stock fallbacks and playback guards on Python 3.9, 3.10 and 3.12, plus reproducible ZIP builds.
- Headless Kodi 21 rendering has passed. Stubbed Bingie helpers leave widgets empty; this checks skin loading and screens rather than provider/account behavior. Other devices and companion combinations need runtime testing.
- [Beta acceptance checks](docs/beta-acceptance.md) cover the remaining on-TV voice, integration and rollback scenarios.
- Family mode is explicitly enabled per profile. Choose suitable PVR groups before using that profile; missing groups/configuration remain empty. This UI filter does not replace Kodi profile locks or backend access controls. Existing custom installations must migrate their explicit settings before upgrading; see [integration details](docs/integrations.md).

Both tracked upstream `omega` branches were fully merged on 2026-10-12: Matke `9f1c6eb` and BigMoco `c960cbb`. [UPSTREAM_BASE](UPSTREAM_BASE) records revisions; [upstream maintenance](docs/upstream.md) describes future reviews.

## Build and contribute

[Publishing and testing the Kodi repository](docs/repository.md) covers release selection, integrity checks and GitHub Pages.

Python 3.9+; the build and unittest suite need no third-party packages:

```sh
python scripts/check_skin.py
python -m unittest discover -s tests -q
python scripts/build_skin.py
```

The installable ZIP and SHA-256 file go into `dist/`. Development tools, screenshots, user profiles and generated Skin Shortcuts menus are excluded. Checks reject private LAN addresses, emails and URL credentials in shipped text.

Builds are reproducible: the ZIP entries are sorted and use a fixed timestamp. To verify an artifact before installing it, run `shasum -a 256 -c skin.bingie-2.0.2.28.zip.sha256` from `dist/`. `build_skin.py` refuses to overwrite an existing version with different bytes, so bump `addon.xml` before rebuilding a changed release.

Bug reports should include Kodi/device/skin versions, enabled Experience options, reproduction steps and relevant redacted logs. Pull requests are welcome: retain credits, keep integrations optional with stock fallbacks, and run the checks. Provider/account and Android patches belong in separate projects.

## Credits and license

Bingie by **Matke**, with **BigMoco's** modifications and this fork maintained by **glasgowm148**. Independent community fork. **GPL v2.0**: [LICENSE](LICENSE). [Original README](README.upstream.md).
