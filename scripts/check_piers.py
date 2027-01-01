"""Exercise the official Piers Skin Shortcuts add-on without Kodi or a real profile.

Run with --download, a local --archive, or --generated to inspect a clean render in CI.
Only import the verified upstream archive. Never write generated XML into the skin.
"""
import argparse
from copy import deepcopy
import hashlib
import json
import re
import sys
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from urllib.parse import unquote

from kodi_render import MIRROR, PIERS_PACKAGES, extract_addon, wait_until

ROOT = Path(__file__).resolve().parents[1]
SHORTCUTS = ROOT / 'shortcuts'
ADDON = 'script.skinshortcuts'
SOURCE, VERSION, SHA256 = json.loads(PIERS_PACKAGES.read_text())[ADDON]
URL = f'{MIRROR}/piers/{ADDON}/{ADDON}-{VERSION}.zip'
FILE = 'script-skinshortcuts-includes.xml'
MAIN_MENU = ['search', 'home', 'new', 'shows', 'movies', 'categories', 'mylist']
MOVIE_DEFAULTS = ['$VAR[DefMovieHubContent]', '$VAR[DefMovieHub1Content]', '$VAR[DefMovieHub2Content]']


def require(ok, message):
    if not ok:
        raise ValueError(message)


def includes(path):
    text = path.read_text(encoding='utf-8')
    require(not re.search(r'\$(?:PARENT|PROPERTY|PYTHON|SKINSHORTCUTS|MATH|IF)\[|<skinshortcuts\b', text),
            'Unexpanded template in generated XML')
    elements = ET.fromstring(text).findall('include')
    result = {node.get('name'): node for node in elements}
    require(len(elements) == len(result), 'Duplicate generated include')
    return result


def rows(output, name, content='widget_base'):
    template = output['skinshortcuts-template-' + name]
    return [{p.get('name'): p.get('value') for p in row.findall('param')}
            for row in template.findall(f"include[@content='{content}']")]


def my_list_layout(output):
    """Follow the generated parameter scopes, where Kodi keeps the first value per name."""
    skin = ROOT / '1080i'
    call = ET.parse(skin / 'IncludesHomeBingie.xml').find(
        ".//include[@content='skinshortcuts-template-mylistview']")
    # Each scope expands references in the entire subtree in one pass.
    node = deepcopy(output[call.get('content')])
    for layer in ('MyListParameters', 'MyListParameters', 'MyListView'):
        params = {}
        for p in call.findall('param'):
            params.setdefault(p.get('name'), p.get('value'))
        node = node.find(f"include[@content='{layer}']")
        for p in node.iter('param'):
            for key, value in p.items():
                p.set(key, re.sub(r'\$PARAM\[([^]]+)\]', lambda m: params.get(m[1], ''), value))
        call = node
    params = {p.get('name'): p.get('value') for p in node.findall('param')}
    selector = ET.parse(skin / 'IncludesHomeWidgets.xml').find("include[@name='MyListView']")
    require(selector.findtext('definition/include') == '$PARAM[rows]', 'My List selector missing')
    return params.get('rows', selector.find("param[@name='rows']").get('default'))


def search_rows(output, name='search'):
    return rows(output, name, 'Object_SearchList_Template')


def movie_order(output):
    return [row['widgetPath'] for row in rows(output, 'moviehub')]


def wait_for_menu(path, expected, timeout):
    # Skin Shortcuts rewrites the file in place. Wait for the requested order
    # and validate the same complete snapshot instead of opening it again.
    def ready():
        try:
            output = includes(path)
            return output if movie_order(output) == expected else None
        except (KeyError, ET.ParseError):
            return None

    output = wait_until(ready, timeout, interval=0.5)
    require(output, f'No complete menu with Movies rows {expected} in {timeout}s')
    return output


def check_reordered(path):
    wait_for_menu(path, [MOVIE_DEFAULTS[i] for i in (1, 0, 2)], 20)
    print('Verified the Movies row order after saving.')


def check_query(row):
    query = row['path'] + 'example' + row['path2']
    definition = json.loads(unquote(query.split('?xsp=', 1)[1]))
    require(definition['rules']['and'][0]['value'] == ['example'], query)
    return definition['type']


def check_defaults(path, *, wait=False):
    output = wait_for_menu(path, MOVIE_DEFAULTS, 25) if wait else includes(path)
    required = set()
    for xml in (ROOT / '1080i').glob('*.xml'):
        if xml.name != FILE:
            required.update(re.findall(r'>(skinshortcuts-[\w.-]+)</include>', xml.read_text(encoding='utf-8')))
    require(required and required <= output.keys(), f'Missing generated includes {required - output.keys()}')
    main = output['skinshortcuts-mainmenu']
    names = [i.findtext("property[@name='name']") for i in main]
    require(names == MAIN_MENU, str(names))
    require(all(i.findtext("property[@name='action']") == i.findtext('onclick') and
                'SetFocus($VAR[MenuEntryOverrideFocus])' in [a.text for a in i.findall('onclick')]
                for i in main), 'Menu focus action missing')
    submenu = output['skinshortcuts-mainmenu-submenu']
    require(len(submenu) == 15 and all('Container(900).ListItem.Property(name)' in i.findtext('visible', '')
                                       for i in submenu), 'Wrong submenu visibility or defaults')
    require(len(output['skinshortcuts-powermenu']) == 6, 'Power menu missing')
    require(movie_order(output) == MOVIE_DEFAULTS, 'Unexpected Movies row order')
    progress, recent = rows(output, 'Widgets')[:2]
    for item, method in [(progress, 'BingieProgressSort'), (recent, 'BingieRecentSort'),
                         (rows(output, 'newhub')[0], 'BingieRecentSort')]:
        require(item['widgetSortBy'] == f'$VAR[{method}]' and item['widgetSortOrder'] == 'descending',
                f'Wrong default sort for {item["widgetPath"]}')
    for name, first, count in [('Widgets', 23003, 6), ('moviehub', 6041, 3), ('tvshowhub', 6051, 3),
                               ('newhub', 6051, 4), ('musichub', 6061, 3), ('customhub', 6071, 0)]:
        items = rows(output, name)
        headers = rows(output, name, 'widget_header_multi')
        expected = [str(first + n) for n in range(count)]
        if name == 'tvshowhub':
            expected[0] = '6050'  # 6051 is the optional network row.
        require([item['widgetid'] for item in items] == [h['widgetid'] for h in headers] == expected,
                f'Wrong control IDs or row count for {name}')
        controls = output['skinshortcuts-template-' + name].findall('include')
        if name == 'tvshowhub':
            require(len(controls) == count * 2 + 1, 'Missing TV rows or multiple network controls')
            networks = controls.pop(2)
            require(networks.text == 'BingieStreamingNetworks'
                    and networks.get('condition') == 'Skin.HasSetting(BingieStreamingNetworks)',
                    'Networks must appear once, after the first TV row, with a per-profile switch')
        order = [node.get('content') for node in controls]
        require(order == ['widget_header_multi', 'widget_base'] * count, f'Heading must precede each row in {name}')
        for item, header in zip(items, headers):
            require(item['widgetName'] == header['widgetName'] and item['widgetPath'], name)
            require(item['widgetLimit'] == '$INFO[Skin.String(WidgetsGlobalLimit)]', name)
            music = name == 'musichub'
            require(item['widgetTarget'] == ('music' if music else 'videos'), name)
            require(item['widgetStyle'] == ('widget_layout_square' if music else 'widget_layout_default'), name)
    require(my_list_layout(output) == 'skinshortcuts-template-mylisthub', 'Default My List must be a grid')
    mylist, = rows(output, 'mylisthub')
    require((mylist['widgetid'], mylist['container'], mylist['widgetPath']) ==
            ('1520', 'panel', '$VAR[Path_MyList]'), 'My List panel missing')
    single, = rows(output, 'somethinghub', 'Object_Something_Template')
    require(single['widgetid'] == '1510' and single['widgetlimit'] == '20', 'Something hub missing')
    search = search_rows(output)
    require([check_query(item) for item in search] == ['movies', 'tvshows', 'episodes'], 'Library search')
    require(search[-1]['layout'] == 'ThumbsViewBingie' and search[-1]['widgetTags'] == 'WidgetTagOverlayEnable',
            'Episode layout or tags lost')
    external, = search_rows(output, 'tmdbsearch')
    require(external['path'] == '$VAR[SearchTMDBAll]' and not external['path2'], 'TMDb search path')
    print(f'Checked {len(required)} generated references, menu actions, widget rows and both search modes.')


def exercise_editor(folder):
    from resources.lib.skinshortcuts.config import SkinConfig
    from resources.lib.skinshortcuts.loaders.menu import load_groupings
    # Manager imports Kodi's playlist cleanup even when no source playlists exist.
    # Keep it in an empty filesystem, with no access to a real Kodi installation.
    with patch.dict(sys.modules, xbmc=SimpleNamespace(getSkinDir=lambda: 'skin.bingie'),
                    xbmcvfs=SimpleNamespace(listdir=lambda path: ([], []))):
        from resources.lib.skinshortcuts.manager import MenuManager
        from resources.lib.skinshortcuts.providers.content import ContentProvider
    from resources.lib.skinshortcuts.models.menu import MenuItem

    xml = folder / FILE
    profile = folder / 'skin.bingie.userdata.json'
    config = SkinConfig.load(SHORTCUTS, load_user=False)
    config.build_includes(xml)
    check_defaults(xml)
    defaults = xml.read_bytes()

    for button in ET.parse(SHORTCUTS / 'properties.xml').findall('buttons/button'):
        prop, mapping = config.property_schema.get_property_for_button(int(button.get('id')))
        require(mapping and prop and prop.name == button.get('property'), f'Unmapped button {button.attrib}')
    require(config.widget_groupings and config.get_widget('home-widgets-row-1'), 'Widget picker empty')
    for name in ('mainmenu', 'powermenu', 'searchmenu', 'tmdbsearchmenu'):
        require(load_groupings(SHORTCUTS / 'menus.xml', name), f'Empty picker for {name}')
    groups = load_groupings(SHORTCUTS / 'menus.xml', 'mainmenu')
    commands = next(g for g in groups if g.name == 'commands')
    provider = ContentProvider()
    actions = {s.action for item in commands.items if getattr(item, 'source', None) == 'commands'
               for s in provider.resolve(item)}
    require({'RestartApp()', 'ReloadSkin()'} <= actions, 'Native system actions missing from picker')

    # Use the same edit, save and reload path as the v3 dialog, with synthetic data only.
    manager = MenuManager(SHORTCUTS, str(profile))
    manager.move_item('mainmenu', 'home', -1)
    manager.move_item('moviehub', 'row-1', 1)
    manager.move_item('home.widgets', 'row-2', -1)
    manager.set_disabled('home.widgets', 'row-3', True)
    manager.set_custom_property('home.widgets', 'row-1', 'widgetSortBy', 'label')
    manager.set_custom_property('home.widgets', 'row-1', 'widgetSortOrder', 'ascending')
    manager.set_label('home.widgets', 'row-2', 'A & B')
    changes = {'widgetPath': 'videodb://movies/titles/', 'widgetLimit': '25', 'widgetStyle': 'landscape',
               'widgetTags': 'enable', 'widgetSortBy': 'label', 'widgetSortOrder': 'ascending'}
    for name, value in changes.items():
        manager.set_custom_property('home.widgets', 'row-2', name, value)
    manager.add_item('customhub', item=MenuItem(name='test', label='Test',
                                               properties={'widgetPath': 'musicdb://albums/', 'widgetTarget': 'music'}))
    manager.set_custom_property('searchmenu', 'movies', 'layout', 'SquarePosterPanelBingie')
    manager.set_action('searchmenu', 'shows', 'DefaultSearch-Artists')
    manager.set_disabled('mainmenu/movies', 'recent', True)
    manager.remove_item('powermenu', 'quit')
    require(manager.save(), 'Saving edits failed')
    config = SkinConfig.load(SHORTCUTS, userdata_path=str(profile))
    config.build_includes(xml)
    check_reordered(xml)
    edited = includes(xml)
    home = rows(edited, 'Widgets')
    require([r['widgetid'] for r in home] == ['13003', '13004', '13006', '13007', '13008'], 'Home reorder')
    expected = dict(changes, widgetName='A & B', widgetStyle='widget_layout_landscape',
                    widgetTags='WidgetTagOverlayEnable')
    require(expected.items() <= home[0].items(), f'Edited row did not round-trip {home[0]}')
    require((home[1]['widgetSortBy'], home[1]['widgetSortOrder']) == ('label', 'ascending'),
            'Default library ordering overrode a custom sort')
    custom, = rows(edited, 'customhub')
    require(custom['widgetid'] == '6071' and custom['widgetTarget'] == 'music', 'Adding a custom row')
    search = search_rows(edited)
    require(search[0]['layoutheight'] == '295' and check_query(search[1]) == 'artists'
            and search[1]['widgetTarget'] == 'music', 'Search editor')
    require(len(edited['skinshortcuts-mainmenu-submenu']) == 14 and len(edited['skinshortcuts-powermenu']) == 5,
            'Disabled submenu or deleted power item reappeared')

    manager = MenuManager(SHORTCUTS, str(profile))
    for name in ('mainmenu', 'mainmenu/movies', 'home.widgets', 'moviehub', 'customhub', 'searchmenu', 'powermenu'):
        manager.reset_menu(name)
    require(manager.save(), 'Saving reset failed')
    SkinConfig.load(SHORTCUTS, userdata_path=str(profile)).build_includes(xml)
    require(xml.read_bytes() == defaults, 'Reset did not reproduce default layout')

    # None clears a source but keeps its position. The editor can also delete the original row.
    def check_my_list(expected):
        require(manager.save(), 'Saving My List failed')
        SkinConfig.load(SHORTCUTS, userdata_path=str(profile)).build_includes(xml)
        result = includes(xml)
        layout = 'mylistrows' if len(expected) > 1 else 'mylisthub'
        require(my_list_layout(result) == 'skinshortcuts-template-' + layout, 'Wrong My List layout')
        widgets = rows(result, layout)
        require([(r['widgetName'], r['widgetPath']) for r in widgets] == expected, 'My List order or source')
        if len(expected) == 1:
            require(widgets[0]['widgetid'] == '1520' and widgets[0]['container'] == 'panel', 'Lost grid')
        else:
            headers = rows(result, layout, 'widget_header_multi')
            ids = [r['widgetid'] for r in widgets]
            require(len(set(ids)) == len(expected) and ids == [h['widgetid'] for h in headers], 'My List IDs')
            require([h['widgetName'] for h in headers] == [h for h, _ in expected], 'My List labels')
            idle = result['skinshortcuts-template-mylistidle']
            require([n.text for n in idle] == [f'!Container({i}).IsUpdating' for i in ids], 'Loading checks')

    movie = ('Movies', 'videodb://movies/titles/')
    tv = ('Shows', 'videodb://tvshows/titles/')
    manager.set_label('mylisthub', 'row-1', movie[0])
    manager.set_custom_property('mylisthub', 'row-1', 'widgetPath', movie[1])
    manager.add_item('mylisthub', item=MenuItem(name='tv', label=tv[0], properties={'widgetPath': tv[1]}))
    check_my_list([movie, tv])
    manager.move_item('mylisthub', 'tv', -1)
    manager.add_item('mylisthub', after_index=0, item=MenuItem(name='blank', label='No source'))
    check_my_list([tv, movie])
    manager.remove_item('mylisthub', 'tv')
    check_my_list([movie])
    manager.remove_item('mylisthub', 'row-1')
    manager.set_custom_property('mylisthub', 'blank', 'widgetPath', tv[1])
    check_my_list([('No source', tv[1])])
    manager.reset_menu('mylisthub')
    require(manager.save(), 'Resetting My List failed')
    SkinConfig.load(SHORTCUTS, userdata_path=str(profile)).build_includes(xml)
    require(xml.read_bytes() == defaults, 'My List did not reset to the original panel')

    # Exercise recovery only in the disposable profile. v3 owns the backup and fallback.
    profile.write_text('{broken', encoding='utf-8')
    SkinConfig.load(SHORTCUTS, userdata_path=str(profile)).build_includes(xml)
    require(xml.read_bytes() == defaults and Path(str(profile) + '.bak').read_text() == '{broken',
            'Corrupt data did not fall back to defaults with a backup')
    print('Verified native commands, widget changes, reorder, disable, delete, save, reload, reset and damaged JSON recovery.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--archive', type=Path)
    source.add_argument('--download', action='store_true')
    source.add_argument('--generated', type=Path, help='check XML generated by Kodi in a fresh profile')
    source.add_argument('--reordered', type=Path, help='verify a move in the live Kodi widget editor')
    args = parser.parse_args()
    if args.reordered:
        check_reordered(args.reordered)
        return
    if args.generated:
        check_defaults(args.generated)
        return
    if args.archive:
        data = args.archive.read_bytes()
    else:
        with urllib.request.urlopen(URL, timeout=60) as response:
            data = response.read(8 * 1024 * 1024)
    require(hashlib.sha256(data).hexdigest() == SHA256, 'Unexpected Skin Shortcuts archive checksum')
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        extract_addon(data, folder, ADDON, VERSION)
        sys.path.insert(0, str(folder / ADDON))
        try:
            exercise_editor(folder)
        finally:
            sys.path.pop(0)


if __name__ == '__main__':
    main()
