# Set up Bingie with your video add-on

Already installed? [Replace a Home row](#build-home) · [Search your add-on](#search) · [Keep your progress](#watch-history) · [Let an agent help](#use-an-agent)

A **widget** is a row on Home. It shows the contents of a folder in your add-on or Kodi library. Start with one folder you can play from. You only need your remote. Trakt, Kodi Manager and Bingie Companion are optional.

## Install Bingie

**Coming from Matke or BigMoco?** This fork uses the same skin ID and replaces that installation. Keep your old ZIP and back up each profile’s skin settings and Skin Shortcuts data. Kodi 22 starts with fresh menus. [Back up before switching to Kodi 22](https://github.com/glasgowm148/skin.bingie/blob/piers/docs/piers.md#before-installing).

1. In **Settings → File manager → Add source**, enter `https://glasgowm148.github.io/skin.bingie/` and name it **Bingie**.
2. Open **Add-ons → Install from zip file → Bingie**. If prompted, allow **Unknown sources** for this install. Choose the repository ZIP for your version.

   | Kodi | ZIP location | Repository |
   | --- | --- | --- |
   | 21 Omega | Top level | Bingie Experience Repository |
   | 22 Piers | `kodi-22-beta` folder | Bingie Experience Beta Repository |

3. Open **Install from repository**, choose the matching repository, then **Look and feel → Skin → Bingie Experience → Install**. Keep Kodi’s official repository enabled. Accept the dependencies and choose **Yes** to switch and keep the skin.
4. To skip adding a local library, choose **Keep my current settings** and **Get started with Bingie**.

If you already have Bingie, choose this repository under **Versions** on the skin’s add-on screen. Keep auto-updates enabled to follow that channel.

## Optional companions

You only need the Bingie File Manager source. In **Skin settings → Companion setup**, choose either add-on or **Install both**. Confirm each install in Kodi. You can also enable a disabled add-on or open its settings here.

- **Bingie Companion** adds TV guide controls and combined Continue Watching rows. Choose your sources in its settings.
- **Kodi Manager** provides a browser dashboard. It starts read-only and only listens on the Kodi device. Keep your access token private.
- **Android voice search** needs both add-ons. Scan the QR code or open the [voice setup guide](https://glasgowm148.github.io/skin.bingie/voice/) to get the TV app. Install it with Android and approve the microphone when prompted. Typed search still works without it.

![Companion setup showing Install both, the individual add-ons and the QR code for Android voice search](screenshots/companion-setup.jpg)

If setup cannot find an add-on, check for updates in the add-on browser. You can also install **Program add-ons → Bingie Companion** and **Services → Kodi Manager** directly from the Bingie repository.

## Build Home

Open **Add-ons → Video add-ons** and find a folder you like in your add-on. Check that it lists titles and plays one. Stop playback before editing.

### Open the Home editor

1. From Home, press **Left** to open the sidebar. Go down to **Settings → Skin settings → Configure shortcuts**.
2. Press **Right** and choose **Edit menu shortcuts and home widgets**.
3. The editor can open on **Search**. Press **Left**, highlight **Home** in the left column, then **Right → Widgets**. The editor below is on Kodi 22.

![Home selected on the left and Widgets highlighted on the right](screenshots/guide-home.jpg)

### Replace a preset or add a row

1. Choose **Add** to keep your presets while you try this. To replace one, highlight it on the left and choose **Change widget** on the right.
2. Choose **Add-On → Video Add-On**. Pick the entry with the arrow, then your add-on and the folder you tested. To practise with a built-in option, use **TMDb Bingie Helper → Movies → Popular**. For Umbrella or Fen Light+, browse inside your own add-on.
3. Inside that folder, choose **Create menu item to here**. The wording is the same on both versions.

   **Kodi 21** may only show two entries. Press **Down** once from `..` and select the second one. It’s fine if you see no films here.

   ![Kodi 21 shows Create menu item to here just below the parent directory](screenshots/guide-folder-21.jpg)

   **Kodi 22** shows the folder option above the first title. Select it, then choose the content type if asked. For the Popular example choose **Movies**.

   ![Kodi 22 shows Create menu item to here above the first film](screenshots/guide-folder.jpg)

4. Use **Set label** to rename the row and **Move up** until it’s first. **Disable shortcut** hides an unwanted row without deleting it.
5. Press **Back** to leave the widget editor, then **Back** again to leave the menu editor. Return to Home and allow a few seconds for the new row to load. [See the finished row](screenshots/guide-result.jpg).

The **Popular** example loads posters without a Trakt account. Playing a film from TMDb Bingie Helper requires a configured player.

Three useful starting rows are **Continue watching**, **Movies** and **Next episodes**. Use the folders your add-on actually provides. Movies and Shows have separate hub editors under **Configure shortcuts**.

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

To remove a row from the skin, highlight it and scroll down the right column to **Delete**. Once there’s one widget left, it fills the grid again. Your add-on’s watchlist stays intact.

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

## Search

Bingie’s keyboard starts with Kodi library searches if you have movies or shows in your library. Otherwise it uses TMDb. **Configure shortcuts → Customize search menu** changes the results rows. Adding a widget won’t redirect the keyboard to Umbrella or Fen Light+.

To search your add-on directly, open **Video add-ons → your add-on → Search**. If its context menu offers **Add to favourites**, save it and reopen it from Favourites. Check that it asks for a new title. If it repeats a saved query, save the parent folder instead.

For optional [Android voice search](https://github.com/glasgowm148/bingie-companion#voice-search), go to **Skin settings → Home screen layout**, scroll to **Search** and enable **Show voice search button (Bingie Companion)**. From the letter **a**, press **Up** twice and select **Search by voice**. The remote’s mic button uses a separate Android assistant setting.

## Watch history

Use the same source for playback and progress.

- **With Trakt**, connect it in the video add-on and point a widget at its progress folder.
- **Without Trakt**, use your add-on’s local history if it has one. For files in your Kodi library, Kodi keeps watched marks and resume points.

Stop partway through an episode. Check the original folder, then restart Kodi and check the row. If the folder is empty, check the add-on and active profile. If only the widget is empty, choose **Change widget** and select the folder again.

## Use an agent

For a Shield or [supported Android TV device](https://github.com/glasgowm148/nvidia-MCP/blob/main/docs/android-tv.md), use an assistant that can run commands on your computer and connect to local MCP tools. Keep the remote handy for pairing. Clone [nvidia-MCP](https://github.com/glasgowm148/nvidia-MCP) with `git clone https://github.com/glasgowm148/nvidia-MCP.git` or let your agent do it.

Copy this prompt into the assistant.

```text
Help me set up Bingie. Clone https://github.com/glasgowm148/nvidia-MCP
if needed. Follow “One prompt for both” in its README to connect nvidia-MCP
and Kodi Manager. Use the guide at
https://github.com/glasgowm148/skin.bingie/blob/main/docs/getting-started.md

Ask which TV, profile and video add-on I use. Guide me through pairing privately.
Before screen changes, verify Kodi is idle and Kodi or the launcher is in front.
Back up my layout and confirm the backup succeeded.
Find real progress, movie and TV folders. Show me the proposed changes first.

After approval, use remote buttons and Kodi’s menu editor. Check each new row
on Home. Keep my history, Trakt settings and Search. Help me reach my add-on’s
own search. If you can’t navigate, walk me through it. Never guess plugin URLs
or edit layout files directly. Explain how to undo changes when done.
```

Kodi Manager 0.7.45 limits [direct layout editing](https://github.com/glasgowm148/kodi-manager/blob/main/docs/compatibility.md) to specific reviewed files. Use the TV editor for these releases. Keep passwords, tokens and backups private.
