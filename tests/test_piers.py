"""Offline contracts between Bingie, Kodi's RunScript and Skin Shortcuts v3."""
import io
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import build_skin
import check_piers
import check_skin
import kodi_render

CONFIG = ROOT / 'shortcuts'
SKIN = ROOT / '1080i'


class PiersTests(unittest.TestCase):
    def test_menu_wait_handles_a_rewrite_and_keeps_the_complete_snapshot(self):
        def menu(name):
            return ('<includes><include name="skinshortcuts-template-moviehub">'
                    f'<include content="widget_base"><param name="widgetPath" value="{name}" />'
                    '</include></include></includes>')

        with patch.object(Path, 'read_text', side_effect=['', '<includes>', menu('old'), menu('new')]):
            output = check_piers.wait_for_menu(Path('menu.xml'), ['new'], 5)
        self.assertEqual(check_piers.movie_order(output), ['new'])

    def test_incomplete_menu_still_fails_at_the_deadline(self):
        with patch.object(Path, 'read_text', return_value=''):
            with self.assertRaisesRegex(ValueError, 'No complete menu'):
                check_piers.wait_for_menu(Path('menu.xml'), ['new'], 0)
            with self.assertRaises(ET.ParseError):
                check_piers.check_defaults(Path('menu.xml'))

    def test_manifest_and_source(self):
        dependencies = dict((i, v) for i, v, optional in kodi_render.requirements(ROOT / 'addon.xml') if not optional)
        self.assertEqual(dependencies['xbmc.gui'], '5.18.0')
        self.assertEqual(check_piers.SOURCE, 'piers')
        self.assertEqual(dependencies[check_piers.ADDON], check_piers.VERSION)
        self.assertNotIn('script.module.simpleeval', dependencies)
        self.assertEqual({p.name for p in CONFIG.glob('*.xml')},
                         {'menus.xml', 'templates.xml', 'widgets.xml', 'properties.xml'})
        for file in CONFIG.glob('*.xml'):
            self.assertNotRegex(file.read_text(), r'\$(PYTHON|SKINSHORTCUTS)\[')

    def test_actions_target_configured_menus_and_skin_strings(self):
        text = '\n'.join(p.read_text() for p in SKIN.glob('*.xml'))
        calls = re.findall(r'RunScript\(script\.skinshortcuts,([^)]*)\)', text)
        self.assertNotRegex(text, r'Window\.Property\(groupname\)|skinshortcutsproperty|Property\(TranslatedPath\)')
        self.assertEqual(calls.count('type=buildxml'), 1)
        self.assertEqual(calls.count('type=resetmenus'), 1)
        menus, strings = [], []
        for call in calls:
            if call.startswith('type=manage,menu='):
                menus.append(call.split('menu=')[1])
            elif call.startswith('type=skinstring,skinPath='):
                target, *label = call.split('skinPath=')[1].split(',')
                if target.startswith('spotlight'):
                    self.assertEqual(label, ['skinLabel=' + target[:-5] + '.label'])
                strings.append(target)
            else:
                self.assertIn(call, ('type=buildxml', 'type=resetmenus'))
        self.assertCountEqual(menus, [n.get('name') for n in ET.parse(CONFIG / 'menus.xml').findall('menu')])
        self.assertEqual(len(set(strings)), 34)
        self.assertEqual(sum(s.startswith('spotlight') for s in strings), 6)
        for name in strings:
            self.assertTrue(name.endswith('.path'), name)
        expressions = ET.parse(SKIN / 'Includes.xml')
        for name in ('IsMenuEntryActive', 'IsKnownMenuEntryPath'):
            expr = expressions.findtext(f"expression[@name='{name}']")
            self.assertIn('ListItem.Property(action)', expr)
            self.assertNotIn('ListItem.Property(path)', expr)

    def test_generated_menu_precedes_startup_fallbacks(self):
        includes = ET.parse(SKIN / 'Includes.xml').findall('include')
        generated = next(i for i, el in enumerate(includes) if el.get('file') == check_piers.FILE)
        by_name = {el.get('name'): el for el in includes[generated + 1:]}
        for name in ('mainmenu', 'powermenu', 'mainmenu-submenu', 'template-Widgets'):
            self.assertIn('skinshortcuts-' + name, by_name)
        self.assertEqual(by_name['skinshortcuts-mainmenu'].findtext('item/onclick'), 'ActivateWindow(home,return)')
        self.assertEqual(by_name['skinshortcuts-mainmenu'].findtext('include'), 'BingieStartupSettings')
        self.assertEqual(by_name['BingieStartupSettings'].findtext('item/onclick'), 'ActivateWindow(Settings)')

    def test_generated_templates_are_checked_against_source_and_runtime_logs(self):
        with tempfile.TemporaryDirectory() as folder:
            skin = Path(folder) / '1080i'
            skin.mkdir()
            (skin / 'Home.xml').write_text('<includes><include>skinshortcuts-template-moviehub</include>'
                                           '<include content="skinshortcuts-template-mylistview"/>'
                                           '<include>skinshortcuts-template-typo</include></includes>')
            config = skin.parent / 'shortcuts'
            config.mkdir()
            (config / 'templates.xml').write_text('<templates><template include="moviehub"/>'
                                                  '<submenu include="template-mylistview"/></templates>')
            self.assertEqual(check_skin.unresolved(skin), {'skinshortcuts-template-typo'})
        known = kodi_render.read_baseline(ROOT / 'tests/render-known-log-errors.txt')
        self.assertFalse(any('invalid include: skinshortcuts-' in message for message in known))

    def test_dialog_uses_v3_controls_and_properties(self):
        dialog = ET.parse(SKIN / 'script-skinshortcuts.xml')
        ids = [n.get('id') for n in dialog.iter('control') if n.get('id')]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(set('211 301 302 303 304 305 306 307 311 312 313 401 405 406'.split()) <= set(ids))
        self.assertFalse({'308', '404', '1301'} & set(ids))
        labels = [node.text for node in dialog.iter('label')]
        self.assertIn('$INFO[Container(211).ListItem.Label]', labels)
        self.assertNotIn('$INFO[Container(211).ListItem.Property(widgetPath)]', labels)
        menus = ET.parse(CONFIG / 'menus.xml')
        self.assertEqual(menus.find("dialogs/subdialog[@buttonID='406']").get('menu'), '{item}.widgets')
        props = ET.parse(CONFIG / 'properties.xml')
        for button in props.findall('buttons/button'):
            name = button.get('property')
            self.assertIn(button.get('id'), ids, name)
            prop = props.find(f"property[@name='{name}']")
            self.assertIsNotNone(prop, name)
            if prop.get('type') == 'options':
                self.assertTrue(prop.findall('options/option'), name)
        self.assertEqual(props.find("buttons/button[@id='309']").get('property'), 'widget')
        for hub in ('mylisthub', 'somethinghub'):
            items = menus.findall(f"menu[@name='{hub}']/item")
            self.assertEqual(len(items), 1)
            self.assertEqual(items[0].get('required') == 'true', hub == 'somethinghub')

    def test_my_list_can_add_rows_but_keeps_the_last_widget(self):
        rules = ET.parse(SKIN / 'Includes.xml')
        self.assertNotIn('mylisthub', rules.findtext("expression[@name='BingieSingleRow']"))
        allowed = rules.findtext("expression[@name='BingieCanMoveOrDelete']")
        self.assertIn('mylisthub', allowed)
        self.assertIn('Integer.IsGreater(Container(211).NumItems,1)', allowed)
        dialog = ET.parse(SKIN / 'script-skinshortcuts.xml')
        self.assertNotIn('mylisthub', dialog.findtext(".//control[@id='301']/visible"))
        for number in (302, 303, 304):
            self.assertEqual(dialog.findtext(f".//control[@id='{number}']/visible"), '$EXP[BingieCanMoveOrDelete]')

    def test_search_layouts_have_both_focus_states_and_tag_fallbacks(self):
        definitions = {node.get('name') for path in SKIN.glob('*.xml') if path.name != check_piers.FILE
                       for node in ET.parse(path).findall('include') if node.get('name')}
        layouts = ET.parse(CONFIG / 'properties.xml').findall("property[@name='layout']/options/option")
        self.assertTrue(layouts)
        for layout in layouts:
            for suffix in ('Layout', 'LayoutFocus', 'Tags', 'TagsNoOverride'):
                self.assertIn(layout.get('value') + suffix, definitions)

    def test_picker_coverage(self):
        menus = ET.parse(CONFIG / 'menus.xml')
        groups = menus.find('groupings')
        self.assertIsNotNone(groups.find(".//content[@source='commands']"))
        for name in ('shows', 'movies', 'music', 'livetv'):
            self.assertIsNotNone(groups.find(f".//shortcut[@name='{name}']"))
            self.assertTrue(menus.findall(f"submenu[@name='{name}']/item"))
        search = menus.findall("groupings[@menu='searchmenu']/shortcut/action")
        templates = ET.parse(CONFIG / 'templates.xml')
        for action in search:
            mapped = [p.get('name') for p in templates.iter('property')
                      if p.get('condition') == 'action=' + action.text]
            self.assertCountEqual(mapped, ['queryStart', 'queryEnd'], action.text)
        self.assertEqual(len(search), 16)
        widgets = ET.parse(CONFIG / 'widgets.xml')
        self.assertEqual(len(widgets.findall(".//group[@name='default-home.widgets']/widget")), 6)
        for source in ('addons', 'nodes', 'sources', 'playlists'):
            self.assertIsNotNone(widgets.find(f".//content[@source='{source}']"), source)

    def test_generated_personal_menu_is_never_packaged(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'addon.xml').write_text('<addon id="skin.test" version="1"/>')
            (root / '1080i').mkdir()
            (root / '1080i' / check_piers.FILE).write_text('<includes/>')
            (root / '1080i' / 'script-skinshortcuts.xml').write_text('<window/>')
            with patch.object(build_skin, 'ROOT', root), ZipFile(build_skin.build()) as package:
                self.assertNotIn('skin.test/1080i/' + check_piers.FILE, package.namelist())
                self.assertIn('skin.test/1080i/script-skinshortcuts.xml', package.namelist())

    def test_render_must_use_real_piers_addon(self):
        self.assertEqual(kodi_render.BRANCHES[0], 'piers')

        def open_index(url, timeout):
            if '/piers/' not in url:
                raise OSError('unavailable old repository')
            return io.BytesIO(b'<addons><addon id="script.skinshortcuts" version="3.0.6"/></addons>')

        with redirect_stderr(io.StringIO()):
            index = kodi_render.load_repository(opener=open_index)
        self.assertEqual(index[check_piers.ADDON][0][1], 'piers')
        with tempfile.TemporaryDirectory() as folder, redirect_stdout(io.StringIO()):
            self.assertEqual(kodi_render.main(['deps', '--offline', '--require-shortcuts', '--dest', folder]), 1)


if __name__ == '__main__':
    unittest.main()
