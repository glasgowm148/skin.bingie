# Testing Bingie on Kodi 22 Piers

This beta targets Kodi 22, including CoreELEC 22. It uses the [Piers Skin Shortcuts package](https://github.com/xbmc/repo-scripts/tree/piers/script.skinshortcuts) starting at 3.0.6. The 5.18.0 GUI requirement keeps this build on Piers. The [v3 menu format](https://github.com/MikeSiLVO/script.skinshortcuts/blob/v3.0.6/docs/migration-v2-to-v3.md) is the reason for the separate branch.

## Before installing

Use a separate installation when possible. Kodi shares the installed skin and script between profiles. A new profile alone does not isolate an upgrade.

**CoreELEC 22** — Open **Settings → CoreELEC → System → Create System and Kodi Backup** and save a copy on another drive. The [official backup guide](https://wiki.coreelec.org/coreelec%3Abackup) covers required settings and restoring the backup. Keep it private. It can include credentials and add-on data. Restoring it leaves the operating system in place.

1. Switch to Estuary and close Kodi before copying data. Save the previous skin and Skin Shortcuts ZIPs, plus each profile's `addon_data/skin.bingie` and `addon_data/script.skinshortcuts` folders.
2. Keep Kodi's official Piers repository enabled for Skin Shortcuts v3. No legacy Skin Shortcuts or simpleeval sideload is needed.
3. [Install the beta repository and skin](../README.md#install) to follow published Piers updates. To check an unreleased build, download **bingie-piers** from a [successful validation run](https://github.com/glasgowm148/skin.bingie/actions/workflows/validate.yml?query=branch%3Apiers), extract it once and install the inner skin ZIP.
4. Return to Home with no playback. The first menu build can reload the skin. Allow it to finish before editing.

Version 3 saves changes in `special://profile/addon_data/script.skinshortcuts/skin.bingie.userdata.json`. The v2 XML layouts are separate. Recreate custom rows and settings in the editor. The script can preserve damaged JSON as a `.bak` and fall back to defaults. Keep the manual backup for rollback.

## Optional companions

You only need the Bingie File Manager source. In **Skin settings → Companion setup**, choose either add-on or **Install both**. Confirm each install in Kodi. You can also enable a disabled add-on or open its settings here.

- **Bingie Companion** adds TV guide controls and combined Continue Watching rows. Choose your sources in its settings.
- **Kodi Manager** provides a browser dashboard. It starts read-only and only listens on the Kodi device. Keep your access token private.
- **Android voice search** needs both add-ons. Scan the QR code or open the [voice setup guide](https://glasgowm148.github.io/skin.bingie/voice/) to get the TV app. Install it with Android and approve the microphone when prompted. Typed search still works without it.

![Companion setup showing Install both, the individual add-ons and the QR code for Android voice search](screenshots/companion-setup.jpg)

If setup cannot find an add-on, check for updates in the add-on browser. You can also install **Program add-ons → Bingie Companion** and **Services → Kodi Manager** directly from the Bingie repository.

## Streaming Networks

From Home, open **Shows** in the side menu. Move down to **Streaming Networks** and choose a network. Press **Back** in the poster grid to return to the same tile. The row opens public Trakt lists through TMDb Bingie Helper. No Trakt or MDBList login is needed to browse, and the two companions are optional. To play a title, set up a player in the helper.

| TV Shows | Network setting |
| --- | --- |
| [![Streaming Networks in TV Shows](screenshots/streaming-networks.jpg)](screenshots/streaming-networks.jpg) | [![Switch below Customize shows hub](screenshots/streaming-switch.jpg)](screenshots/streaming-switch.jpg) |

The row is on for new profiles. On an existing profile, open **Skin settings → Configure shortcuts → Show Streaming Networks in TV Shows**. Use the same switch to hide it. The row follows the first TV widget. Keep at least one widget in **Customize shows hub**. If you already added a network row yourself, leave this switch off to avoid duplicates.

The tiles cover AMC+, Apple TV+, Crunchyroll, Disney+, HBO, Hulu, MGM+, Netflix, Paramount+, Peacock, Prime Video and Starz. These are community lists. Their contents and order can change, and a title may be unavailable in your country.

### What a new profile shows

If you have a Kodi movie or TV library, your default rows use that library. Otherwise Home opens with **New movies** and **New TV shows**, followed by trending and popular titles. The Movies and Shows hubs also include recent releases.

Connect Trakt in **TMDb Bingie Helper** for Continue Watching, watchlists, recommendations and recently watched titles. Empty rows stay hidden. To use only public lists, turn off **Show personal Trakt rows on Home, TV Shows and Movies** in **Configure shortcuts**. That switch appears when the helper reports a connected account on a new profile using online rows.

New profiles show posters, ratings and studio logos. Spotlight is off. The default row limit is 40. A source can return fewer items. Set up region-specific services, live channels and personal lists separately in the add-ons you use.

## My List

One widget uses the original grid. For separate **Movie watchlist** and **TV watchlist** rows, open **Skin settings → Configure shortcuts → Customize my list hub**.

1. Highlight the existing widget and choose **Change widget** to point it at your movie watchlist. You can also leave the existing widget alone.
2. Choose **Add**, browse to your TV watchlist and select **Create menu item to here**. Use **Set label** to name each row.
3. Use **Move up** or **Move down** to put the rows in order. Press **Back** to save, then open **My List** from the sidebar.

![Popular movies above Top Rated TV shows in My List](screenshots/my-list-rows.jpg)

[See one widget in the grid](screenshots/my-list-grid.jpg) · [See the second row selected](screenshots/my-list-tv.jpg)

To remove a row from the skin, highlight it and scroll down the right column to **Delete**. Once there’s one widget left, it fills the grid again. Your add-on’s watchlist stays intact. Choosing **None** clears a source but leaves its slot in the editor.

This works without Bingie Companion or Kodi Manager. Your video add-on may need a sign-in for its own watchlists.

## Open TV show information

New Bingie profiles open the show overview when you select a series in **TMDb Bingie Helper**. Choose **More Episodes** (**Episodes** in the alternative layout) to browse seasons and episodes. Press **Back** to return to the selected poster.

Upgrading keeps your current behaviour. To change it, go to **Skin settings → Video info dialog → Open TV show information in TMDb Bingie Helper**. Turn it off to go straight to seasons.

![The TV show overview with More Episodes selected](screenshots/tv-show-info.jpg)

[See the switch in Video info dialog settings](screenshots/tv-show-setting.jpg)

With **TMDb Bingie Helper 1.0.3.4** or later, this also works when you open **Next page** from a Home widget and select a show in the grid, even after sorting. The helper’s **Browse** action still opens seasons.

If the row has no **Next page** tile, open **TMDb Bingie Helper → Settings → Widgets** and enable **Next page item**. This is optional.

If the switch has no effect, check **Add-ons → My add-ons → Video add-ons → TMDb Bingie Helper → Versions**. Choose the Bingie Experience version for your Kodi release, then reopen the TV list.

## Sort a poster grid

Open **View more** on a movie or TV row in **Bingie Poster**. The sort button sits above the first poster on the left. Press **Up** from the first row and choose **Highest rated**. Press **Back** to close the menu without changing the order.

To hide the button above the grid, press **Left** from the first column and turn on **Hide sort button**. **Hide header** controls the title separately. You can always press **Left** to sort. In a sorted grid, **Left** opens the sort menu directly. [See the two switches](screenshots/hide-sort-button.jpg)

![The Sort all menu on the left of Popular Movies, with Highest rated selected](screenshots/sort-all.jpg)

- **Sort all** ranks the full list before Kodi displays page one. On Popular you can also sort by title, release date or lowest rating. **Next page** continues that ranking. **Back** takes you to the previous page. Choose **Original order** to return to the original results.
- **Sort page** only rearranges the titles the add-on supplied on that page. You’ll see this for add-ons or folders without whole-list sorting.
- **Sort by** opens Kodi’s own options for library folders. Move right to reverse the direction when available.

The Home row keeps its usual order. Changing a whole-list sort starts at the first page of the new ranking.

### Which lists support Sort all?

With [TMDb Bingie Helper 1.0.3.4](https://github.com/glasgowm148/bingie-companion/releases/tag/tmdb-helper-v1.0.3.4), Trakt Popular and Trending use the complete chart. The first sort can take a few seconds. The helper reuses the chart for up to an hour. Trakt watchlists, collections and watch history use the current profile’s synced titles. Trakt recommendations use the same signed-in account. Curated Trakt lists and TMDb Discover use the provider’s sort and keep the original filters.

**Highest rated** uses the source’s community score. For example, a Trakt list uses Trakt votes, even if its title mentions IMDb. The heading shows which score determined the order. Individual detail screens may show another rating.

If Popular still says **Sort page**, check that both the skin and the helper are up to date. In **Add-ons → My add-ons → Video add-ons → TMDb Bingie Helper**, check the version. If you installed it from another source, select **Versions** and choose 1.0.3.4 from the Bingie Experience repository for your Kodi version. This updates the same helper for every skin that uses it.

## What the automated checks cover

The [validation workflow](../.github/workflows/validate.yml) builds the skin twice and checks menu generation, custom edits, reset and recovery with the official v3 script. The [Kodi test](../scripts/verify_kodi.py) runs the same ZIP offered for download on Linux with a disposable profile, verified add-ons and loopback networking. It scans synthetic media, navigates the sidebar with remote actions, edits widgets and checks both fullscreen playback preferences. One restart checks the saved edit. A second checks whether v3 backs up damaged JSON and restores the default Movies rows. Screenshots and filtered logs are in the render artifact.

With **Bingie Widgets 1.0.1**, a missing audio or subtitle stream can empty a row. The affected default rows use Kodi's library instead. Top Rated and Watch It Again replace the genre and similar-title suggestions on Home. In mixed libraries, Spotlight on Home and Play Something prefer movies. Custom sources keep their own behavior.

## CoreELEC checklist

For a quick check on **Amlogic-no**, install from the [beta repository](https://glasgowm148.github.io/skin.bingie/kodi-22-beta/) with the official Piers repository enabled. Check that Home loads, then use the [Home widget guide](https://github.com/glasgowm148/skin.bingie/blob/main/docs/getting-started.md#build-home) to move a row. Return Home and check the new order straight away and after restarting Kodi. If you had pinned Skin Shortcuts v2, check the installed version on the Skin Shortcuts add-on information screen. It should be 3.0.6 or later in the 3.x series.

- Confirm the skin, Kodi, CoreELEC and Skin Shortcuts versions. Check for a v2 compatibility warning, an empty menu or a recurring reload.
- Open Home, Movies, TV Shows and the other hubs with the remote. Check the Movies and TV submenus, active highlighting, return focus, search and power menu. Verify the available system actions in the shortcut picker without executing a restart.
- In the main menu editor, highlight Home and choose **Widgets**. Add a library or add-on row, change its title, layout, tags, sort order and limit, then move it. Back out and check the order and presentation. Reopen the editor to disable, restore or reset a test row. Confirm persistence after restarting Kodi.
- Check the custom hub starting empty, the Music hub's square artwork, My List and Play Something. Try a Spotlight path and a category path. Cancel a picker and verify that the previous path survives.
- Try both library search and TMDb search where available. Check movie posters and episode thumbnails. Actual results depend on configured libraries and providers.
- Bingie enables **Force stop playback on fullscreen exit (except Live TV)** by default. Disable it in Video playback settings to check that playback and pause survive a trip through Home and Settings.
- Check another profile with its own test layout. Use **Reset all menus** only on disposable data.

If a check fails, report the device model, versions, whether this was a fresh install or upgrade, exact steps, and a short redacted error excerpt on [issue #1](https://github.com/glasgowm148/skin.bingie/issues/1). Remove account details, paths, tokens and private media information.

## Rollback

Switch to Estuary, restore the previous skin and compatible Skin Shortcuts version, then stop Kodi and restore the saved folders for each profile. Re-enable the previous skin and verify the layout. When using a separate test installation, simply return to the original installation.
