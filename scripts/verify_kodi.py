"""Run the Piers acceptance test on a disposable, network-isolated Xvfb runner."""
import argparse
import json
import shutil
import sqlite3
import subprocess
import time
import xml.etree.ElementTree as ET
from pathlib import Path

from check_piers import FILE, check_defaults, check_reordered, require
from kodi_render import JsonRpc, eventserver_builtin, wait_until

# A single shared test title prefix lets us check actual search results.
TITLES = ['Orbit North', 'Orbit South', 'Daybreak', 'Low Tide', 'Fern Valley', 'Beacon', 'Meridian', 'Harbour']
MODE = 'Window(Home).Property(skinshortcuts-dialog)'


def prepare_library(data):
    """Register a local-NFO source with Kodi stopped. Kodi itself scans and creates every movie."""
    profile = data / 'userdata'
    database, = (profile / 'Database').glob('MyVideos*.db')
    media = profile / 'test-movies'
    media.mkdir()
    with sqlite3.connect(database) as db:
        require(db.execute('SELECT count(*) FROM movie').fetchone() == (0,), 'Expected an empty library')
        db.execute("INSERT INTO path (strPath, strContent, strScraper, scanRecursive, useFolderNames, "
                   "noUpdate, exclude) VALUES (?, 'movies', 'metadata.local', 0, 0, 0, 0)", (str(media) + '/',))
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
        ET.ElementTree(movie).write(media / (title + '.nfo'))
        shutil.copyfile(data / 'addons/skin.bingie/resources/icon.png', media / (title + '-poster.png'))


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
        subprocess.run(['import', '-window', 'root', str(self.output / (name + '.png'))],
                       timeout=15, check=True)

    def wait(self, description, predicate, timeout=25):
        if not wait_until(predicate, timeout, interval=0.5):
            labels = ['Container(900).NumItems', 'Container(23004).NumItems', 'Container(23004).ListItem.Label',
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
        self.click(102)
        self.window(11102)
        self.shot('00b-first-run')
        self.click(102)
        self.window(10000)
        self.wait('first menu build', self.generated.is_file)
        check_defaults(self.generated)
        self.home()

    def home(self):
        self.window(10000)
        self.wait('seven generated main menu entries', lambda: self.label('Container(900).NumItems') == '7')
        self.wait('Bingie recent widget', lambda: self.label('Container(23004).ListItem.Label') in TITLES, 45)
        self.shot('01-home')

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

    def browse(self):
        eventserver_builtin('ActivateWindow(1111,return)')
        self.window(11111)
        self.wait('moved Recently Added movies', lambda: self.label('Container(6041).ListItem.Label') in TITLES)
        self.shot('02-movies')
        self.rpc('GUI.ActivateWindow', {'window': 'home'})
        self.window(10000)
        eventserver_builtin('ActivateWindow(1109,return)')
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
        self.rpc('Player.Open', {'item': {'movieid': movie['movieid']}})
        self.wait('local video started', lambda: self.visible('Player.HasVideo'))
        player, = self.rpc('Player.GetActivePlayers')
        self.rpc('Player.PlayPause', {'playerid': player['playerid'], 'play': False})
        self.wait('clip paused', lambda: self.visible('Player.Paused'))
        for window, number in [('home', 10000), ('skinsettings', 10035), ('home', 10000)]:
            self.rpc('GUI.ActivateWindow', {'window': window})
            self.window(number)
            time.sleep(1)
            require(self.visible('Player.Paused'), f'{window} interrupted playback')
        self.rpc('Player.Stop', {'playerid': player['playerid']})
        self.wait('player idle', lambda: not self.visible('Player.HasMedia'))
        self.home()

    def home_editor(self):
        eventserver_builtin('RunScript(script.skinshortcuts,type=manage,menu=mainmenu)')
        self.wait('main menu editor', lambda: self.visible('Window.IsVisible(script-skinshortcuts.xml)'))
        eventserver_builtin('SetFocus(211,1,absolute)')
        self.shot('07-main-menu')
        self.click(406)
        self.wait('nested Home widget editor', lambda: self.label(MODE) == 'customwidget')
        self.shot('08-home-widgets')
        self.action('back')
        self.wait('parent editor', lambda: self.label(MODE) == '')
        self.action('back')
        self.wait('closed menu', lambda: not self.visible('Window.IsVisible(script-skinshortcuts.xml)'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=['prepare', 'exercise', 'restart'])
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
        else:
            session.home()
            check_reordered(session.generated)
            session.shot('06-restart')
    except Exception:
        session.shot('failed-' + args.phase)
        raise


if __name__ == '__main__':
    main()
