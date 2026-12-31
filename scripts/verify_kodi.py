"""Run the Piers acceptance test on a disposable, network-isolated Xvfb runner."""
import argparse
import json
import shutil
import sqlite3
import subprocess
import time
import xml.etree.ElementTree as ET
from pathlib import Path

from check_piers import (FILE, MAIN_MENU, MOVIE_DEFAULTS, check_defaults, check_reordered,
                         includes, movie_order, require)
from kodi_render import JsonRpc, eventserver_builtin, wait_until

# A single shared test title prefix lets us check actual search results.
TITLES = ['Orbit North', 'Orbit South', 'Daybreak', 'Low Tide', 'Fern Valley', 'Beacon', 'Meridian', 'Harbour']
MODE = 'Window(Home).Property(skinshortcuts-dialog)'


def prepare_library(data):
    """Register local sources with Kodi stopped. Kodi scans the NFO files itself."""
    profile = data / 'userdata'
    database, = (profile / 'Database').glob('MyVideos*.db')
    media = profile / 'test-movies'
    media.mkdir()
    with sqlite3.connect(database) as db:
        require(db.execute('SELECT count(*) FROM movie').fetchone() == (0,), 'Expected an empty library')
        db.executemany("INSERT INTO path (strPath, strContent, strScraper, scanRecursive, useFolderNames, "
                       "noUpdate, exclude) VALUES (?, ?, 'metadata.local', 0, 0, 0, 0)",
                       [(str(media) + '/', 'movies'), (str(profile / 'test-tv') + '/', 'tvshows')])
    # One silent clip, with a hard link per title. No providers, credentials or user media.
    clip = media / (TITLES[0] + '.mkv')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'lavfi', '-i', 'color=c=teal:s=320x180:r=12',
                    '-t', '90', '-c:v', 'mpeg4', str(clip)], timeout=35, check=True)
    for index, title in enumerate(TITLES):
        if index:
            (media / (title + '.mkv')).hardlink_to(clip)
        movie = ET.Element('movie')
        for name, value in [('title', title), ('year', str(2010 + index)), ('genre', 'Drama'),
                            ('plot', 'A local test movie.'), ('rating', '8.6'), ('votes', '2000')]:
            ET.SubElement(movie, name).text = value
        if index == 0:
            ET.SubElement(movie, 'tag').text = 'mylist'
        ET.ElementTree(movie).write(media / (title + '.nfo'))
        shutil.copyfile(data / 'addons/skin.bingie/resources/icon.png', media / (title + '-poster.png'))
    # Leave this source unscanned until after the movies-only restart check.
    show = profile / 'test-tv' / 'Strait'
    show.mkdir(parents=True)
    (show / 'tvshow.nfo').write_text('<tvshow><title>Strait</title><tag>mylist</tag></tvshow>')
    (show / 'Strait S01E01.mkv').hardlink_to(clip)
    (show / 'Strait S01E01.nfo').write_text(
        '<episodedetails><title>Harbour Lights</title><season>1</season><episode>1</episode></episodedetails>')


class Session:
    def __init__(self, data, output):
        self.rpc = JsonRpc().call
        self.output = output
        self.media = data / 'userdata/test-movies'
        self.generated = data / 'addons/skin.bingie/1080i' / FILE

    def current(self):
        return self.rpc('GUI.GetProperties', {'properties': ['currentwindow', 'currentcontrol']})

    def shot(self, name):
        time.sleep(1.5)
        print(name, self.current(), flush=True)
        path = self.output / (name + '.png')
        subprocess.run(['import', '-window', 'root', str(path)], timeout=15, check=True)
        if not name.startswith('failed-'):
            # Containers report items even under a black startup overlay.
            contrast = subprocess.check_output(['identify', '-format', '%[fx:standard_deviation]', str(path)],
                                               timeout=10)
            require(float(contrast) > 0.01, f'Blank Kodi screenshot: {name}')

    def wait(self, description, predicate, timeout=25):
        if not wait_until(predicate, timeout, interval=0.5):
            labels = ['Container(900).NumItems', 'Container(23004).NumItems', 'Container(23004).ListItem.Label',
                      'Container(900).ListItem.Property(name)', 'Container(4445).NumItems',
                      'Container(211).NumItems', 'Container(211).ListItem.Property(skinshortcuts-disabled)',
                      'Container(6052).NumItems', 'Container(1520).NumItems',
                      'Container(6041).NumItems', 'Container(5041).NumItems', 'VideoPlayer.Title',
                      'Window(Home).Property(StartupMask)', 'Skin.String(widgetstyle)', MODE]
            print(self.rpc('XBMC.GetInfoLabels', {'labels': labels}))
            checks = ['Player.HasMedia', 'Window.IsVisible(1103)', 'Library.HasContent(Movies)',
                      'Skin.TimerIsRunning(BingieHomeMenus)', 'Skin.HasSetting(BingieFirstStartupDone)',
                      'Skin.HasSetting(BingieSecondStartupDone)']
            print(self.rpc('XBMC.GetInfoBooleans', {'booleans': checks}))
            raise RuntimeError(f'Timed out waiting for {description}: {self.current()}')
        print('OK', description, flush=True)

    def window(self, number):
        self.wait(f'window {number}', lambda: self.current()['currentwindow']['id'] == number)

    def label(self, key):
        return self.rpc('XBMC.GetInfoLabels', {'labels': [key]}).get(key)

    def visible(self, key):
        return self.rpc('XBMC.GetInfoBooleans', {'booleans': [key]}).get(key)

    def action(self, action):
        self.rpc('Input.ExecuteAction', {'action': action})
        time.sleep(0.4)

    def click(self, control):
        eventserver_builtin(f'SetFocus({control})')
        self.action('select')

    def first_run(self):
        manifest = json.loads((self.output / 'dependencies.json').read_text())
        for addon, (version, source) in manifest.items():
            details = self.rpc('Addons.GetAddonDetails', {'addonid': addon,
                               'properties': ['version', 'enabled']})['addon']
            require(details['enabled'] and details['version'] == version and source in ('bingie', 'piers'),
                    f'Unexpected add-on state for {addon}: {details}')
        print(f'Checked {len(manifest)} enabled add-ons in Kodi.', flush=True)
        self.rpc('VideoLibrary.Scan', {'directory': str(self.media) + '/', 'showdialogs': False})
        self.window(11101)
        self.shot('00a-first-run')
        self.wait('local movie scan', lambda: self.rpc('VideoLibrary.GetMovies')['limits']['total'] == len(TITLES), 50)
        # Hard links share timestamps. Give each title a distinct date so an alphabetical
        # or unsorted combined directory cannot pass the Recently Added check.
        for movie in self.rpc('VideoLibrary.GetMovies')['movies']:
            year = 2010 + TITLES.index(movie['label'])
            self.rpc('VideoLibrary.SetMovieDetails', {'movieid': movie['movieid'], 'dateadded': f'{year}-01-01 12:00:00'})
        self.click(102)
        self.window(11102)
        self.shot('00b-first-run')
        self.click(102)
        self.window(10000)
        self.wait('first menu build', self.generated.is_file)
        check_defaults(self.generated)
        self.home()
        self.shot('01-home')

    def home(self):
        self.window(10000)
        self.wait('seven generated main menu entries', lambda: self.label('Container(900).NumItems') == '7')
        self.wait('Recently Added contains a scanned title',
                  lambda: self.label('Container(23004).ListItem.Label') in [*TITLES, 'Strait'], 45)
        self.wait('startup overlay cleared', lambda: not self.visible('Window.IsVisible(1103)')
                  and not self.visible('Player.HasMedia'))

    def editor(self):
        def open_editor():
            eventserver_builtin('RunScript(script.skinshortcuts,type=manage,menu=moviehub)')
            self.wait('Movies editor', lambda: self.label(MODE) == 'widgets')

        def close_editor():
            self.action('back')
            self.wait('editor closed', lambda: self.label(MODE) == '')
        open_editor()
        self.shot('01a-widget-editor')
        self.click(304)
        self.shot('01b-moved')
        close_editor()
        check_reordered(self.generated)
        self.home()
        open_editor()
        self.shot('01c-reopened')
        self.click(301)
        self.wait('widget picker', lambda: self.visible('Window.IsVisible(selectdialog)'))
        self.shot('01d-widget-picker')
        self.action('back')
        self.wait('cancel returns to editor', lambda: not self.visible('Window.IsVisible(selectdialog)')
                  and self.label(MODE) == 'widgets')
        close_editor()
        check_reordered(self.generated)

    def sidebar(self, name):
        """Use remote actions to exercise the generated menu, including submenu focus."""
        if not self.visible('Control.HasFocus(900)'):
            self.action('back')
        self.wait('sidebar focused', lambda: self.visible('Control.HasFocus(900)'))
        key = 'Container(900).ListItem.Property(name)'
        offset = MAIN_MENU.index(name) - MAIN_MENU.index(self.label(key))
        for _ in range(abs(offset)):
            self.action('down' if offset > 0 else 'up')
        self.wait('sidebar item ' + name, lambda: self.label(key) == name)
        if name == 'movies':
            self.wait('Movies submenu populated', lambda: self.visible('Integer.IsGreater(Container(4445).NumItems,0)'))
            self.action('right')
            self.wait('Movies submenu focused', lambda: self.visible('Control.HasFocus(4444)'))
            self.shot('01e-submenu')
            self.action('left')
            self.wait('returned to Movies', lambda: self.visible('Control.HasFocus(900)') and self.label(key) == name)
        self.action('select')

    def browse(self):
        self.sidebar('movies')
        self.window(11111)
        self.wait('moved Recently Added movies', lambda: self.label('Container(6041).ListItem.Label') in TITLES)
        self.shot('02-movies')
        self.rpc('GUI.ActivateWindow', {'window': 'home'})
        self.window(10000)
        self.sidebar('categories')
        self.window(11119)
        self.wait('category list focused', lambda: self.visible('Control.HasFocus(77777)'))
        self.action('down')  # All test movies belong to Dramas, the second category.
        self.wait('three category artwork candidates', lambda: self.label('Container(99007).NumItems') == '3')
        self.shot('02a-dramas')
        self.rpc('GUI.ActivateWindow', {'window': 'home'})
        self.window(10000)
        self.sidebar('search')
        self.window(11109)
        eventserver_builtin('Skin.SetString(CustomSearchTerm,Orbit)')
        self.wait('exactly two library matches', lambda: self.label('Container(5041).NumItems') == '2')
        self.shot('03-search')
        self.rpc('GUI.ActivateWindow', {'window': 'home'})
        self.window(10000)
        self.rpc('GUI.ActivateWindow', {'window': 'skinsettings'})
        self.window(10035)
        self.shot('04-skin-settings')
        eventserver_builtin('ActivateWindow(1171)')
        self.window(11171)
        self.shot('05-experience-options')
        self.rpc('GUI.ActivateWindow', {'window': 'home'})
        self.home()

    def playback(self):
        movie = self.rpc('VideoLibrary.GetMovies')['movies'][0]

        def pause_clip():
            self.rpc('Player.Open', {'item': {'movieid': movie['movieid']}})
            self.window(12005)
            self.wait('local video started', lambda: self.visible('Player.HasVideo'))
            player, = self.rpc('Player.GetActivePlayers')
            player_id = player['playerid']

            def playing():
                state = self.rpc('Player.GetProperties', {'playerid': player_id, 'properties': ['time', 'speed']})
                return state['speed'] == 1 and state['time']['seconds'] >= 2

            # HasVideo can precede the first frame. Exiting immediately can stop the
            # clip while TMDb Bingie Helper still handles the initial AV callbacks.
            self.wait('two seconds of local playback before pausing', playing)
            self.rpc('Player.PlayPause', {'playerid': player_id, 'play': False})
            self.wait('clip paused', lambda: self.visible('Player.Paused'))
            return player_id

        # Bingie intentionally stops on leaving fullscreen by default. Check both choices.
        setting = 'Skin.HasSetting(ForceVideoPlaybackStop)'
        require(self.visible(setting), 'Unexpected fullscreen stop default')
        pause_clip()
        self.rpc('GUI.ActivateWindow', {'window': 'home'})
        self.wait('stop on exiting fullscreen', lambda: not self.visible('Player.HasMedia'))
        self.home()
        eventserver_builtin('Skin.Reset(ForceVideoPlaybackStop)')
        self.wait('allow background playback', lambda: not self.visible(setting))
        player_id = pause_clip()
        for window, number in [('home', 10000), ('skinsettings', 10035), ('home', 10000)]:
            self.rpc('GUI.ActivateWindow', {'window': window})
            self.window(number)
            time.sleep(1)
            require(self.visible('Player.Paused'), f'{window} interrupted playback')
        self.rpc('Player.Stop', {'playerid': player_id})
        self.wait('player idle', lambda: not self.visible('Player.HasMedia'))
        eventserver_builtin('Skin.SetBool(ForceVideoPlaybackStop)')
        self.home()

    def home_editor(self):
        eventserver_builtin('RunScript(script.skinshortcuts,type=manage,menu=mainmenu)')
        self.wait('main menu editor', lambda: self.visible('Window.IsVisible(script-skinshortcuts.xml)'))
        eventserver_builtin('SetFocus(211,1,absolute)')
        self.wait('Home selected', lambda: self.label('Container(211).ListItem.Label') == 'Home')
        self.shot('07-main-menu')
        self.click(406)
        self.wait('nested Home widget editor', lambda: self.label(MODE) == 'customwidget')
        self.wait('six editable Home rows', lambda: self.label('Container(211).NumItems') == '6')
        self.shot('08-home-widgets')
        disabled = 'Container(211).ListItem.Property(skinshortcuts-disabled)'
        for state in ('True', 'False'):
            self.click(313)
            self.wait('live disabled state ' + state, lambda: self.label(disabled) == state)
        self.action('back')
        self.wait('parent editor', lambda: self.label(MODE) == '')
        self.action('back')
        self.wait('closed menu', lambda: not self.visible('Window.IsVisible(script-skinshortcuts.xml)'))

    def mixed_library(self):
        self.rpc('VideoLibrary.Scan', {'directory': str(self.media.parent / 'test-tv') + '/', 'showdialogs': False})
        self.wait('local episode scan', lambda: self.rpc('VideoLibrary.GetEpisodes')['limits']['total'] == 1, 45)
        self.sidebar('mylist')
        self.window(11114)
        self.wait('tagged movie and TV show in My List', lambda: self.label('Container(1520).NumItems') == '2')
        self.shot('09-my-list')
        self.rpc('GUI.ActivateWindow', {'window': 'home'})
        self.window(10000)
        self.wait('recent movies and series together',
                  lambda: self.label('Container(23004).NumItems') == str(len(TITLES) + 1))
        labels = [f'Container(23004).ListItemAbsolute({i}).Label' for i in range(len(TITLES) + 1)]
        items = self.rpc('XBMC.GetInfoLabels', {'labels': labels})
        actual = [items[key] for key in labels]
        require(actual == ['Strait', *reversed(TITLES)], f'Incorrect Recently Added order: {actual}')
        print('OK newest first across movies and TV shows', actual)
        self.shot('10-mixed-library')
        self.sidebar('shows')
        self.window(11110)
        self.wait('TV hub recently added series', lambda: self.label('Container(6052).ListItem.Label') == 'Strait')
        self.shot('11-shows')

    def recovery(self):
        backup = self.media.parent / 'addon_data/script.skinshortcuts/skin.bingie.userdata.json.bak'
        self.wait('v3 preserved damaged menu in .bak', lambda: backup.read_bytes() == b'{broken', 60)
        self.wait('default Movies row order regenerated',
                  lambda: movie_order(includes(self.generated)) == MOVIE_DEFAULTS)
        check_defaults(self.generated)
        self.home()
        eventserver_builtin('ActivateWindow(1111,return)')
        self.window(11111)
        self.wait('Recently Added back in the second Movies row',
                  lambda: self.label('Container(6042).ListItem.Label') in TITLES)
        self.shot('12-recovered-movies')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=['prepare', 'exercise', 'restart', 'recovery'])
    parser.add_argument('data', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    require((args.data / '.bingie-render').is_file(), 'This check needs a new render profile')
    if args.phase == 'prepare':
        prepare_library(args.data)
        return
    session = Session(args.data, args.output)
    try:
        if args.phase == 'exercise':
            session.first_run()
            session.editor()
            session.browse()
            session.playback()
            session.home_editor()
        elif args.phase == 'restart':
            session.home()
            check_reordered(session.generated)
            session.shot('06-restart')
            session.mixed_library()
        else:
            session.recovery()
    except Exception:
        session.shot('failed-' + args.phase)
        raise


if __name__ == '__main__':
    main()
