# Bingie Experience

A Netflix-style skin for Kodi 21 and 22. Build Home from your favourite add-ons, sort a whole list of films by rating and give movies and TV shows their own rows in My List.

[Install](#install) · [Screenshots](#what-weve-added) · [Customise Home](docs/getting-started.md#build-home) · [Optional companions](#optional-companions) · [Releases](https://github.com/glasgowm148/skin.bingie/releases)

**File Manager URL** · One source for the skin and both optional add-ons

```text
https://glasgowm148.github.io/skin.bingie/
```

| Home · default layout | My List · the TV row |
| --- | --- |
| [![New movies and New TV shows on a fresh profile](docs/screenshots/starter-home.jpg)](docs/screenshots/starter-home.jpg) | [![My List focused on the Top Rated TV row below the movies](docs/screenshots/my-list-tv.jpg)](docs/screenshots/my-list-tv.jpg) |

## Install

**Already using Bingie?** This fork uses the same `skin.bingie` ID as Matke’s and BigMoco’s versions. Installing it replaces your current skin. Save your old ZIP and back up each profile’s skin settings and Skin Shortcuts data. [Kodi 22 starts with fresh menus](https://github.com/glasgowm148/skin.bingie/blob/piers/docs/piers.md#before-installing).

1. Go to **Settings → File manager → Add source → None**. Enter `https://glasgowm148.github.io/skin.bingie/` and name it **Bingie**.
2. Open **Add-ons → Install from zip file → Bingie**. Choose the ZIP for your Kodi version below. If Kodi asks for **Unknown sources**, enable it for this step and turn it off after the repository installs.

   - **Kodi 21 Omega (2.0.2.31 stable)** — Choose [repository.bingie.experience-1.0.0.zip](https://glasgowm148.github.io/skin.bingie/repository.bingie.experience-1.0.0.zip) at the top level.
   - **Kodi 22 Piers (2.1.0.19 beta)** — Open [kodi-22-beta](https://glasgowm148.github.io/skin.bingie/kodi-22-beta/) and choose [repository.bingie.experience.beta-1.0.0.zip](https://glasgowm148.github.io/skin.bingie/kodi-22-beta/repository.bingie.experience.beta-1.0.0.zip).

3. Open **Install from repository**. Select **Bingie Experience Repository** on Kodi 21 or **Bingie Experience Beta Repository** on Kodi 22. Choose **Look and feel → Skin → Bingie Experience → Install**. Accept the dependencies and confirm the skin change.
4. Let the first menu build finish. To skip library setup, choose **Keep my current settings → Get started with Bingie**.

[Set up Home, search and watch history](docs/getting-started.md) · [Get help with installation](#updates-and-troubleshooting)

You can skip both companions. Bingie uses your own library, video add-ons and live TV service.

## What we've added

*Select a screenshot to enlarge it. These examples use clean Kodi profiles with public listings.*

### Streaming Networks

Open **Shows** from the side menu and move down to **Streaming Networks**. Pick a network to browse its TV shows, sort the grid or open a show's overview. All 12 lists work without a Trakt or MDBList login.

| Streaming Networks | Netflix shows |
| --- | --- |
| [![Coloured network tiles in the TV Shows hub](docs/screenshots/streaming-networks.jpg)](docs/screenshots/streaming-networks.jpg) | [![TV poster grid opened from Netflix](docs/screenshots/streaming-grid.jpg)](docs/screenshots/streaming-grid.jpg) |

**Already installed?** Turn on **Skin settings → Configure shortcuts → Show Streaming Networks in TV Shows**. Updates leave your existing widgets alone.

New profiles start with new releases, trending titles and popular picks. Connect Trakt in TMDb Bingie Helper for progress, recommendations, history and watchlists. Local Kodi libraries keep their library rows. [See the defaults and switches](docs/getting-started.md#streaming-networks).

### Sort the whole list from the poster grid

Open **View more** at the end of a row. In the **Bingie Poster** view, press **Up** from the first row and choose **Highest rated** in the menu on the left. **Sort all** ranks the full list before showing page one. **Next page** continues in that order.

Prefer just the title? Press **Left** from the first column and turn on **Hide sort button** below **Hide header**. You can still sort from the side menu.

| Sort the whole list | Hide the button and keep the title |
| --- | --- |
| [![Popular Movies with Highest rated highlighted on the left](docs/screenshots/sort-all.jpg)](docs/screenshots/sort-all.jpg) | [![Kodi 22 side menu with Hide sort button on and Hide header off](docs/screenshots/hide-sort-button.jpg)](docs/screenshots/hide-sort-button.jpg) |

**Sort page** rearranges only the titles your add-on returned for that page. **Original order** restores the source order. The Home row keeps its original order. [Which lists support Sort all?](docs/getting-started.md#which-lists-support-sort-all)

### One grid or several rows in My List

With one widget, **My List** fills the screen with a grid. Add a second widget and each gets its own row. For example, you can put your movie watchlist above your TV watchlist.

| One widget · grid | Two widgets · separate rows |
| --- | --- |
| [![My List showing one continuous grid of movie posters](docs/screenshots/my-list-grid.jpg)](docs/screenshots/my-list-grid.jpg) | [![My List with a Popular movie row above a Top Rated TV row](docs/screenshots/my-list-rows.jpg)](docs/screenshots/my-list-rows.jpg) |

Go to **Skin settings → Configure shortcuts → Customize my list hub → Add**. Choose a folder, select **Create menu item to here** and press **Back** to save. Remove the extra widget to restore the grid. [Step-by-step My List guide](docs/getting-started.md#my-list)

### See a show's overview before choosing an episode

On new profiles, select a series in **TMDb Bingie Helper** to see its overview. This also works after **Next page** on a Home widget with helper 1.0.3.4 or later. Choose **More Episodes** to pick a season, or **Episodes** in the alternative layout.

| Show overview | The setting on an existing profile |
| --- | --- |
| [![TV information screen with More Episodes selected](docs/screenshots/tv-show-info.jpg)](docs/screenshots/tv-show-info.jpg) | [![Video info dialog settings with Open TV show information in TMDb Bingie Helper enabled](docs/screenshots/tv-show-setting.jpg)](docs/screenshots/tv-show-setting.jpg) |

**Already installed?** Updates keep your choice. To enable this, go to **Skin settings → Video info dialog → Open TV show information in TMDb Bingie Helper**. [Check your helper version](docs/getting-started.md#open-tv-show-information)

### Home, search and playback

- [Replace a Home row](docs/getting-started.md#build-home) with a folder from your own video add-on. [Watch history](docs/getting-started.md#watch-history) can come from your add-on, Kodi library or Trakt.
- [Search](docs/getting-started.md#search) suggests movie and TV titles as you type. Choose a suggestion to fill in the title. You can also change the result rows or save a shortcut to your add-on’s own search.
- Trailer previews wait while a video is playing or paused. Leaving a row stops the skin’s preview and leaves your own playback alone.
- Auto-opened pause information closes when you resume playback. A panel you opened yourself stays open.

## Optional companions

Open **Skin settings → Companion setup**. Choose one add-on or **Install both** and confirm each Kodi prompt. Both come from the same **Bingie** source. You can skip this entirely and keep typed search, widgets and the standard Kodi guide.

| Choose an add-on | Enable the voice button on Android |
| --- | --- |
| [![Companion setup with Install both, individual installs and the Android setup QR code](docs/screenshots/companion-setup.jpg)](docs/screenshots/companion-setup.jpg) | [![Both add-ons enabled and Show voice search button selected on Android TV](docs/screenshots/voice-button.png)](docs/screenshots/voice-button.png) |

- **[Bingie Companion](https://github.com/glasgowm148/bingie-companion)** adds guide navigation, channel groups per profile and a combined Continue Watching row. You choose the sources.
- **[Kodi Manager](https://github.com/glasgowm148/kodi-manager#quick-start)** lets you search add-on settings, diagnose playback and restore backups from a browser. It starts read-only on the Kodi device.
- **[Android voice search](https://glasgowm148.github.io/skin.bingie/voice/)** needs both add-ons and a separate Android app. Scan the QR code for the app and pairing steps. After setup, press **Up** twice from **a** on the search keyboard. You can keep your TV’s current assistant.

[Companion setup guide](docs/getting-started.md#optional-companions) · [Set up Bingie with an agent](docs/getting-started.md#use-an-agent)

<details>
<summary>Family mode, provider buttons and other integrations</summary>

**Family mode** shows only the channel rows you select for that profile. Unconfigured rows stay empty. Use Kodi profile locks or your PVR service for access control.

The extra controls in [Experience options](docs/screenshots/experience-options.png) start off. Watchlist, Browse Show and rating actions need a compatible POV build with the `manager_*` routes. The recovery prompt needs a playback helper. Direct switching on Kodi 22 needs a compatible coordinator. See [integration requirements](docs/integrations.md) before enabling them.

</details>

## Updates and troubleshooting

- **Still on the previous skin?** Open **Settings → Interface → Skin → Bingie Experience** and confirm **Yes**.
- **Moving from another repository?** On Bingie’s add-on screen, choose **Versions** and select the matching Bingie Experience repository. Leave **Auto-update** on for the skin and allow automatic updates in **Settings → System → Add-ons**. The Kodi 21 repository skips prereleases. The Kodi 22 beta is opt-in.
- **Missing dependency or companion?** Keep Kodi’s official repository enabled and run **Check for updates** in the add-on browser. Retry the install. The repository includes [TMDb Bingie Helper 1.0.3.4](https://github.com/glasgowm148/bingie-companion/releases/tag/tmdb-helper-v1.0.3.4), which updates the shared helper across skins. Four other helpers come from [Matke’s repository](https://github.com/matke-84/repository.bingie).
- **Going back?** Switch to Estuary, restore the compatible skin and Skin Shortcuts versions, then restore each profile’s saved layout. [Kodi 22 rollback instructions](https://github.com/glasgowm148/skin.bingie/blob/piers/docs/piers.md#rollback)

<details>
<summary>Manual skin ZIPs and older builds</summary>

Kodi 21 · [2.0.2.31 stable](https://github.com/glasgowm148/skin.bingie/releases/download/v2.0.2.31/skin.bingie-2.0.2.31.zip) · [Release notes](https://github.com/glasgowm148/skin.bingie/releases/tag/v2.0.2.31)

Kodi 22 · [2.1.0.19 beta](https://github.com/glasgowm148/skin.bingie/releases/download/v2.1.0.19/skin.bingie-2.1.0.19.zip) · [Piers guide](https://github.com/glasgowm148/skin.bingie/blob/piers/docs/piers.md)

These are the same skin files served by the repository. Use the repository for a fresh install or automatic updates. A standalone ZIP requires the helpers to be installed or available in a repository. GitHub’s **Source code** ZIP is for developers.

Older packages with `+repo.1` in the version accepted Kodi’s official Studio Icons and AutoCompletion packages. Current GitHub ZIPs already accept both.

</details>

## Compatibility and testing

| Tested on | What passed |
| --- | --- |
| Streaming Networks · [Fresh profile](https://github.com/glasgowm148/skin.bingie/actions/runs/53210393537/job/164777672250) · [Upgrade](https://github.com/glasgowm148/skin.bingie/actions/runs/53210393537/job/164777672223) · [Local library](https://github.com/glasgowm148/skin.bingie/actions/runs/53210798545/job/164778954615) | Kodi 21 on Linux. Opened all 12 grids and checked TV selection, rating order across two pages, Back, restart and a saved TV menu. Scanned local media. The personal layout check used sample Trakt responses. |
| [Home widgets · Kodi 21.3 and 22 RC2](https://github.com/glasgowm148/skin.bingie/actions/runs/53195810330) | Fresh installs and upgrades. Checked **Next page**, TV information, **More Episodes**, both visibility switches and restart. [Kodi sorting and Sort page](https://github.com/glasgowm148/skin.bingie/actions/runs/53194987919) worked with the button hidden. |
| [Kodi 21.3 Omega and Kodi 22 RC2 Piers](https://github.com/glasgowm148/skin.bingie/actions/runs/53147965985) | Clean installs from the public URL, Home, optional add-ons and restart. [Upgrade and cancellation checks](https://github.com/glasgowm148/skin.bingie/actions/runs/53139884376) also passed. |
| [Android emulators on both versions](https://github.com/glasgowm148/skin.bingie/actions/runs/53148027600) | The signed TV app passed a simulated speech result through Kodi Manager to Bingie search. |
| NVIDIA Shield TV · Kodi 22 RC1 · skin 2.1.0.17 | Installed the beta from File Manager in a clean profile, declined and then installed both extras, scanned the QR code, copied the APK and restarted Kodi. Kodi Manager passed the exact search text to Bingie. |

The Shield microphone stayed off. Reports from CoreELEC users and anyone trying spoken search or the physical mic button are welcome. [Report an issue](https://github.com/glasgowm148/skin.bingie/issues) with your Kodi version, device, skin version and steps to reproduce it. Remove private details from logs and screenshots.

[Beta acceptance](docs/beta-acceptance.md) · [Companion test notes](https://github.com/glasgowm148/bingie-companion/blob/main/docs/runtime-validation.md) · [CoreELEC checklist](https://github.com/glasgowm148/skin.bingie/blob/piers/docs/piers.md#coreelec-checklist)

## Build and contribute

Use Python 3.9 or later. The standard checks and ZIP build use the Python standard library.

```sh
python scripts/check_skin.py
python -m unittest discover -s tests -q
python scripts/build_skin.py
```

The reproducible skin ZIP and SHA-256 file go into `dist/`. The package excludes documentation, screenshots and generated menus. To verify a build from that directory, run `shasum -a 256 -c skin.bingie-2.0.2.31.zip.sha256`. Bump `addon.xml` before building changed runtime files under a new version.

This branch targets Kodi 21 (`xbmc.gui` 5.17.0). See [publishing the Kodi repository](docs/repository.md), [upstream revisions](UPSTREAM_BASE) and [upstream maintenance](docs/upstream.md).

Keep optional controls off by default and preserve Kodi’s standard controls when helpers are unavailable. Provider and Android changes belong in their own projects.

## Credits and license

An independent fork of [Matke’s Bingie](https://github.com/matke-84/skin.bingie) and [BigMoco’s fork](https://github.com/Bigmoco/skin.bingie), maintained by [glasgowm148](https://github.com/glasgowm148). [GPL v2.0](LICENSE) · [Original README](README.upstream.md) · [Changelog](CHANGELOG.md)

The Streaming Networks row was inspired by [BigMoco’s original build](https://www.reddit.com/r/Addons4Kodi/comments/1k2r6h5). Thanks to BigMoco, adamosborne01, chelz866, alaxkouad and leepmc1984 for the public Trakt lists. The [twelve studio logos](extras/networks/LICENSE.txt) come from lynxstrike’s Studio Icons – Coloured – Modded, distributed under [CC BY-SA 3.0 US](https://creativecommons.org/licenses/by-sa/3.0/us/).
