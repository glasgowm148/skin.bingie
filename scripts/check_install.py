"""Walk the published File Manager source in a fresh Kodi on a disposable Linux runner.

The render fixture skips onboarding and supplies synthetic dependencies. This test
leaves the welcome screens enabled, uses only the published ZIPs, and checks the
menu before restarting. Run from Validate skin → Run workflow → Live install.
"""
import argparse
import hmac
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import subprocess
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

from build_repository import COMPANION_ID, MANAGER_ID, OMEGA, PIERS, SITE
from kodi_render import JsonRpc, eventserver_builtin as builtin, write_profile, write_settings

HOME = Path.home() / '.var/app/tv.kodi.Kodi/data'
USERDATA = HOME / 'userdata'
rpc = JsonRpc(timeout=15).call


def wait(check, description, seconds=50):
    deadline = time.monotonic() + seconds
    last = None
    while time.monotonic() < deadline:
        try:
            result = check()
            if result:
                return result
        except (OSError, RuntimeError, sqlite3.OperationalError, StopIteration) as err:
            last = err
        time.sleep(0.5)
    raise TimeoutError(description) from last


def setup():
    if os.getenv('GITHUB_ACTIONS') != 'true' or USERDATA.exists() or (HOME / 'addons').exists():
        raise SystemExit('Use a new GitHub Actions runner without a Kodi profile.')
    write_profile(HOME)
    (USERDATA / 'addon_data/skin.bingie/settings.xml').unlink()
    write_settings(USERDATA / 'guisettings.xml', {'general.addonupdates': '0', 'addons.unknownsources': 'true'})
    sources = ET.Element('sources')
    files = ET.SubElement(sources, 'files')
    source = ET.SubElement(files, 'source')
    ET.SubElement(source, 'name').text = 'Bingie'
    ET.SubElement(source, 'path', pathversion='1').text = SITE
    ET.SubElement(source, 'allowsharing').text = 'false'
    ET.ElementTree(sources).write(USERDATA / 'sources.xml')


def query(sql, addon):
    path = next((USERDATA / 'Database').glob('Addons*.db'))
    db = sqlite3.connect(f'file:{path}?mode=ro', uri=True)
    try:
        return db.execute(sql, (addon,)).fetchall()
    finally:
        db.close()


def installed(addon):
    return query('SELECT enabled, origin FROM installed WHERE addonID=?', addon)


def window():
    return rpc('GUI.GetProperties', {'properties': ['currentwindow']})['currentwindow']['id']


def focused(control):
    key = f'Control.HasFocus({control})'
    return rpc('XBMC.GetInfoBooleans', {'booleans': [key]})[key]


def press(action='Select'):
    rpc('Input.' + action)
    time.sleep(0.6)


def choose(name):
    labels = ['ListItem.Label', 'Container(450).ListItem.Label', 'System.CurrentControl']
    for _ in range(16):
        values = rpc('XBMC.GetInfoLabels', {'labels': labels})
        if name in (label.rstrip('/') for label in values.values()):
            press()
            return
        press('Down')
    raise AssertionError(f'{name} missing from Kodi window {window()}, last item {values["ListItem.Label"]!r}')


def repository(addon, filename, folder=''):
    builtin('InstallFromZip')
    time.sleep(1)
    choose('Bingie')
    if folder:
        choose(folder)
    choose(filename)
    wait(lambda: installed(addon), f'Install {addon}')
    builtin('UpdateAddonRepos')
    sql = ('SELECT a.addonID, a.version FROM addons a JOIN addonlinkrepo l ON a.id=l.idAddon '
           'JOIN repo r ON l.idRepo=r.id WHERE r.addonID=?')
    index = dict(wait(lambda: query(sql, addon), f'First refresh of {addon}'))
    print('Loaded', addon, index)
    return index


def check_listings(repo, *paths):
    # Reopening the same add-on browser can restore its previous subdirectory.
    # Return to the repository with Back between categories, as on a remote.
    root = 'addons://' + repo

    def at_root():
        label = 'Container.FolderPath'
        folder = rpc('XBMC.GetInfoLabels', {'labels': [label]})[label]
        return window() == 10040 and folder.rstrip('/') == root

    builtin(f'ActivateWindow(addonbrowser,{root}/,return)')
    wait(at_root, f'Open {repo}', 20)
    labels = [f'Container.ListItemAbsolute({n}).Label' for n in range(16)]
    for path in paths:
        time.sleep(1)
        for category in path[:-1]:
            choose(category)
            time.sleep(1)
        wait(lambda name=path[-1]: name in rpc('XBMC.GetInfoLabels', {'labels': labels}).values(),
             f'Missing listing in {repo} for {path}', 10)
        print('Listed', repo, *path)
        for _ in path[:-1]:
            press('Back')
        wait(at_root, f'Return to {repo}', 15)
    builtin('ActivateWindow(home)')
    wait(lambda: window() == 10000, 'Return from add-on browser')
    time.sleep(1)


def confirm():
    wait(lambda: window() == 10100 and (focused(10) or focused(11)), 'Confirmation dialog')
    if focused(10):
        press('Left')
    assert focused(11), 'Could not focus Yes'
    press()


def install(key, origin, index):
    expected = index[key]

    def result():
        if installed(key):
            return True
        if window() == 12002:
            raise AssertionError(f'Kodi refused {key}. Check dependencies and mirror availability.')

    # Kodi can select a different mirror on retry. Never ignore a bad manifest
    # or retry arbitrary install failures.
    log = HOME / 'temp/kodi.log'
    for attempt in range(3):
        offset = log.stat().st_size
        builtin(f'InstallAddon({key})')
        confirm()
        try:
            wait(result, f'Install {key}', 260)
            break
        except AssertionError:
            with log.open('rb') as stream:
                stream.seek(offset)
                failed = re.search(rb'CAddonInstallJob\[script\.module\.[^\]]+\].*failed to download',
                                   stream.read(), re.I)
            if not failed or attempt == 2:
                raise
            print('Retrying a failed dependency download from the Kodi mirror')
            press()
            time.sleep(4)
    time.sleep(1)
    assert installed(key) == [(1, origin)], f'Unexpected origin for {key}'
    assert ET.parse(HOME / 'addons' / key / 'addon.xml').getroot().get('version') == expected
    print('Installed', key, expected, origin)


def menu_loaded():
    if window() != 10000:
        return False
    count, mask = 'Container(900).NumItems', 'Window(Home).Property(StartupMask)'
    labels = rpc('XBMC.GetInfoLabels', {'labels': [count, mask]})
    return not labels[mask] and int(labels[count] or 0) > 0


def onboard():
    # Using the native picker matters. Changing lookandfeel.skin by RPC can
    # starve the confirmation dialog while Kodi is reloading its own settings.
    if window() != 10100:
        builtin('ActivateWindow(interfacesettings)')
        wait(lambda: window() == 10032, 'Interface settings')
        time.sleep(2)
        press('Right')
        press()
        wait(lambda: window() == 12000, 'Skin picker')
        time.sleep(1)
        choose('Bingie Experience')
    confirm()
    for screen in (11101, 11102):
        wait(lambda screen=screen: window() == screen and (focused(101) or focused(102)), f'Welcome {screen}')
        time.sleep(1)
        if focused(101):
            press('Right')
        assert focused(102), f'Cannot reach the second option on {screen}'
        press()
    wait(menu_loaded, 'Empty Home menu on first visit', 90)
    time.sleep(4)
    press('Left')
    wait(lambda: menu_loaded() and focused(900), 'Remote cannot focus the main menu', 30)
    press('Right')
    print('Home menu populated and accepted remote input before restart')


def check_manager(version):
    def request(path, *, credential=None, payload=None):
        url = 'http://127.0.0.1:8765' + path
        body = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(url, data=body, headers={'Content-Type': 'application/json'})
        if credential:
            req.add_header('Authorization', 'Bearer ' + credential)
        try:
            with urllib.request.urlopen(req, timeout=15) as response:
                return response.status, json.load(response)['data']
        except urllib.error.HTTPError as error:
            return error.code, None

    wait(lambda: request('/api/status')[0] == 401, 'Manager must require sign-in')
    settings = USERDATA / 'addon_data' / MANAGER_ID / 'settings.xml'
    token = ET.parse(settings).findtext("./setting[@id='auth_token']")
    assert token
    nonce = secrets.token_hex(32)
    code, result = request('/api/identity/proof', payload={'nonce': nonce})
    expected = hmac.digest(token.encode(), ('kodi-manager-identity-v1:' + nonce).encode(), 'sha256')
    assert code == 200 and hmac.compare_digest(result['proof'], expected.hex())
    code, status = request('/api/status', credential=token)
    assert code == 200 and status['service_version'] == version
    assert status['allow_lan'] is False and status['write_enabled'] is False
    assert request('/api/search/voice', credential=token, payload={'query': 'test'})[0] == 403
    print('Manager identity, sign-in and read-only defaults passed')


def open_setup():
    builtin('ActivateWindow(SkinSettings)')
    wait(lambda: focused(11710) or focused(11740), 'Skin settings menu')
    if focused(11710):
        press('Down')
    assert focused(11740), 'Cannot reach Companion setup'
    press()
    wait(lambda: window() == 11174 and focused(11), 'Open Companion setup')


def check_pair(origin, index):
    for key in (COMPANION_ID, MANAGER_ID):
        assert installed(key) == [(1, origin)], f'Unexpected origin for {key}'
        assert ET.parse(HOME / 'addons' / key / 'addon.xml').getroot().get('version') == index[key]
    check_manager(index[MANAGER_ID])


def check_setup(origin, index):
    open_setup()
    press()
    wait(lambda: window() == 10100, 'First install prompt')
    press('Back')
    wait(lambda: window() == 11174, 'Cancel first install')
    assert not installed(COMPANION_ID) and not installed(MANAGER_ID)
    assert focused(11)
    press()
    confirm()
    wait(lambda: installed(COMPANION_ID), 'Install Bingie Companion')
    confirm()
    wait(lambda: installed(MANAGER_ID) and window() == 11174, 'Install Kodi Manager')
    check_pair(origin, index)
    # Descriptions between buttons must not trap remote focus.
    for control in (12, 13):
        press('Down')
        assert focused(control), 'Cannot reach both Configure buttons'
        press()
        wait(lambda: window() == 10140, 'Open add-on settings')
        press('Back')
        wait(lambda: window() == 11174 and focused(control), 'Return from add-on settings')
    press('Down')
    assert focused(11), 'Android-only buttons must be skipped on Linux'
    press()
    wait(lambda: window() == 10035, 'Done should return to Skin settings')
    open_setup()
    press('Back')
    wait(lambda: window() == 10035, 'Back should return to Skin settings')


def run(channel, branch):
    setup()
    for first_start in (True, False):
        cmd = ['flatpak', 'run', '--user', '--branch=' + branch, '--env=LIBGL_ALWAYS_SOFTWARE=1',
               'tv.kodi.Kodi', '--windowing=x11']
        process = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
        try:
            wait(lambda: rpc('JSONRPC.Ping') == 'pong', 'Start Kodi', 100)
            version = rpc('Application.GetProperties', {'properties': ['version']})['version']
            print('Kodi', version, 'first start', first_start)
            assert version['major'] == (21 if channel == OMEGA else 22)
            time.sleep(4)
            if first_start:
                installer = channel.repo_id + '-1.0.0.zip'
                index = repository(channel.repo_id, installer, channel.folder)
                check_listings(channel.repo_id, ('Program add-ons', 'Bingie Companion'),
                               ('Services', 'Kodi Manager'),
                               ('Look and feel', 'Skin', 'Bingie Experience'))
                wait(lambda: query('SELECT version FROM addons WHERE addonID=?', 'script.skinshortcuts'),
                     'Kodi repository has no Skin Shortcuts', 100)
                install('skin.bingie', channel.repo_id, index)
                assert installed('script.skinshortcuts') == [(1, 'repository.xbmc.org')]
                onboard()
                assert not installed(COMPANION_ID) and not installed(MANAGER_ID)
                check_setup(channel.repo_id, index)
            else:
                wait(menu_loaded, 'Home menu failed to return after restart', 90)
                assert installed('skin.bingie') == [(1, channel.repo_id)]
                check_pair(channel.repo_id, index)
                print('Restart verified')
        finally:
            try:
                rpc('Application.Quit')
            except (OSError, RuntimeError):
                pass
            try:
                process.wait(timeout=25)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
                raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('branch', choices=['stable', 'beta'])
    args = parser.parse_args()
    run(OMEGA if args.branch == 'stable' else PIERS, args.branch)
