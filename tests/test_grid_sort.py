"""Run the skin entry point without importing a user's Kodi installation."""
import runpy
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
SOURCE = 'plugin://plugin.video.example/?category=popular&filter=a%2Cb'


class GridSortTests(unittest.TestCase):
    def setUp(self):
        self.state = {}
        self.window = Mock()
        self.window.getProperty.side_effect = lambda k: self.state.get(k, '')
        self.window.setProperty.side_effect = self.state.__setitem__
        self.window.clearProperty.side_effect = lambda k: self.state.pop(k, None)
        self.info = {'Container.FolderPath': SOURCE, 'Container.FolderName': 'Popular'}
        self.kodi = Mock()
        self.kodi.getInfoLabel.side_effect = lambda k: self.info.get(k, '')
        self.kodi.getLocalizedString.side_effect = str
        self.gui = Mock()
        self.gui.Window.return_value = self.window

    def invoke(self, window, *args):
        self.gui.getCurrentWindowId.return_value = window
        with patch.dict(sys.modules, xbmc=self.kodi, xbmcgui=self.gui), patch.object(sys, 'argv', ['grid_sort.py', *args]):
            runpy.run_path(str(ROOT / 'extras/grid_sort.py'), run_name='__main__')

    def test_show_info_is_initialised_only_before_the_first_setup(self):
        defaults = ET.parse(ROOT / '1080i/IncludesDefaultSkinSettings.xml')
        actions = defaults.findall("include[@name='DefaultSkinSettingsValues']/onload")
        enable, = (n for n in actions if n.text == 'Skin.SetBool(Bingie_TVShowInfo)')
        done, = (n for n in actions if n.text == 'Skin.SetBool(HomeMenuDefaults46)')
        self.assertLess(actions.index(enable), actions.index(done))
        # A disabled switch and an unset one both read as false in Kodi.
        self.assertEqual(set(enable.get('condition').split(' + ')), {
            '!Skin.HasSetting(HomeMenuDefaults46)',
            '!Skin.HasSetting(BingieFirstStartupDone)',
            '!Skin.HasSetting(BingieSecondStartupDone)',
        })

    def test_show_info_switch_only_intercepts_helper_series_in_the_sorted_grid(self):
        settings = ET.parse(ROOT / '1080i/IncludesSkinSettings.xml')
        option = settings.find("include[@name='Video_Info_Dialog_Settings']/control[@id='31599']")
        self.assertEqual(option.findtext('onclick'), 'Skin.ToggleSetting(Bingie_TVShowInfo)')
        self.assertEqual(option.findtext('selected'), 'Skin.HasSetting(Bingie_TVShowInfo)')
        self.assertEqual(len(settings.findall(".//control[@id='31599']")), 1)
        view = ET.parse(ROOT / '1080i/View_526_BingieMainPoster.xml')
        actions = view.findall("include[@name='SortedGridItems']/onclick")
        info, = (node for node in actions if node.text == 'Action(Info)')
        self.assertIn(option.findtext('selected'), info.get('condition'))
        self.assertIn('!String.IsEmpty(ListItem.Property(Bingie.TVInfo))', info.get('condition'))
        self.assertTrue(any(node.text.endswith(',next)') for node in actions))

    def test_only_the_single_episode_preview_opts_into_bounded_up_next(self):
        info = ET.parse(ROOT / '1080i/IncludesDialogVideoInfo.xml')
        next_up = info.find("variable[@name='InfoDialogTMDbBingieHelperNextUpContent']/value")
        self.assertIn('info=trakt_upnext', next_up.text)
        self.assertIn('&bingie_preview=1', next_up.text)
        previews = [n for n in info.iter('content') if n.text == '$VAR[InfoDialogTMDbBingieHelperNextUpContent]']
        self.assertTrue(previews)
        self.assertTrue(all(n.get('limit') == '1' for n in previews))

    def test_sort_picker_opens_under_the_left_button_clear_of_ratings(self):
        view = ET.parse(ROOT / '1080i/View_526_BingieMainPoster.xml')
        grid = view.find("include[@name='View_526_Bingie_Main_Poster']/definition/control/control")
        bar = view.find("include[@name='PosterGridSort']/control")
        button = bar.find("control[@id='5261']")
        style = view.find("include[@name='GridSortButton']")
        menu = ET.parse(ROOT / '1080i/Custom_1173_PageSort.xml').find('controls/control')
        panel = menu.find("control[@type='image']")
        left = int(grid.findtext('left')) + int(bar.findtext('left')) + int(button.findtext('left', '0'))
        bottom = int(grid.findtext('top')) + int(style.findtext('top')) + int(style.findtext('height'))
        self.assertLessEqual(left, 160)
        self.assertEqual(left, int(menu.findtext('left')))
        self.assertEqual(button.findtext('width'), panel.findtext('width'))
        self.assertLess(left + int(panel.findtext('width')), 1920 // 2)
        self.assertGreaterEqual(int(menu.findtext('top')), bottom)
        self.assertLessEqual(int(menu.findtext('top')) + int(panel.findtext('height')), 1080 - 54)

    def test_hide_sort_keeps_the_side_menu_available_and_up_in_the_grid(self):
        menu = ET.parse(ROOT / '1080i/IncludesContextMenu.xml')
        toggle = menu.find(".//control[@id='31619']")
        self.assertEqual(toggle.findtext('onclick'), 'Skin.ToggleSetting(View526_HideSortButton)')
        self.assertEqual(toggle.findtext('selected'), 'Skin.HasSetting(View526_HideSortButton)')
        self.assertEqual(toggle.findtext('visible'), '$EXP[GridCanSort]')
        nav = ET.parse(ROOT / '1080i/MyVideoNav.xml')
        self.assertEqual(nav.findtext(".//control[@id='5264']/visible"), '$EXP[GridPageSort]')
        view = ET.parse(ROOT / '1080i/View_526_BingieMainPoster.xml')
        expressions = {e.get('name'): e.text for e in view.findall('expression')}
        self.assertEqual(expressions['GridCanSort'], '$EXP[GridPageSort] | $EXP[GridNativeSort]')
        self.assertEqual(expressions['GridHasSort'], '$EXP[GridCanSort] + !Skin.HasSetting(View526_HideSortButton)')
        self.assertIn('$EXP[GridHasSort]', expressions['GridHasDirection'])
        bar = view.find("include[@name='PosterGridSort']/control")
        self.assertEqual(bar.findtext("control[@id='5261']/visible"), '$EXP[GridHasSort]')
        self.assertEqual(bar.findtext("control[@type='image']/visible"), '$EXP[GridHasSort]')
        self.assertEqual(bar.findtext("control[@id='5262']/visible"), '$EXP[GridHasDirection]')
        up = {n.text: n.get('condition') for n in view.findall(".//control[@id='526']/onup")}
        self.assertEqual(up['526'], '!$EXP[GridHasSort]')
        for target in ('5261', 'ActivateWindow(1173)'):
            self.assertIn('$EXP[GridHasSort] + ', up[target])
        self.assertEqual(view.findtext("include[@name='SortedGridItems']/onback"), '60')

    def test_grid_titles_clear_both_sort_controls_and_the_ratings_area(self):
        view = ET.parse(ROOT / '1080i/View_526_BingieMainPoster.xml')
        bar = view.find("include[@name='PosterGridSort']/control")
        titles = view.findall(".//include[@content='PosterGridTitle']")
        self.assertTrue(titles)
        for title in titles:
            params = {p.get('name'): p.get('value') for p in title.findall('param')}
            condition = params['visible']
            left = int(params['left'])
            if condition != '!$EXP[GridHasSort]':
                control = '5262' if condition == '$EXP[GridHasDirection]' else '5261'
                button = bar.find(f"control[@id='{control}']")
                edge = int(bar.findtext('left')) + int(button.findtext('left', '0')) + int(button.findtext('width'))
                self.assertGreater(left, edge)
            # Only the alternate sorted window has the full heading row to itself.
            limit = 1660 if condition.endswith(' + Window.IsActive(1172)') else 1018
            self.assertLessEqual(left + int(params['width']), limit)

    def test_picker_matches_the_orders_and_keeps_original_items(self):
        menu = ET.parse(ROOT / '1080i/Custom_1173_PageSort.xml')
        labels = [node.text for node in menu.findall('.//content/item/label')]
        expected = [('none', 'ascending'), ('title', 'ascending'), ('title', 'descending'),
                    ('year', 'descending'), ('year', 'ascending'),
                    ('rating', 'descending'), ('rating', 'ascending')]
        self.assertEqual(len(labels), len(expected))
        self.invoke(10025, 'sort', '2')
        self.assertEqual(self.state['GridPath'], SOURCE)
        self.assertEqual(self.state['GridHeading'], 'Popular')
        for i, (method, order) in enumerate(expected):
            self.invoke(11172, 'sort', str(i + 1))
            self.assertEqual((self.state['GridSort'], self.state['GridOrder']), (method, order))
            self.assertEqual(self.state['GridLabel'], labels[i])
            self.assertEqual(self.state['GridIndex'], str(i))
        self.kodi.executebuiltin.assert_called_once_with('ReplaceWindow(1172)')

    def test_next_back_and_switching_lists(self):
        self.invoke(10025, 'sort', '6')
        pages = [SOURCE, SOURCE + '&page=2', SOURCE + '&page=3']
        for url in pages[1:]:
            self.info['Container(526).ListItem.FolderPath'] = url
            self.invoke(11172, 'next')
            self.assertEqual(self.state['GridPath'], url)
        for url in reversed(pages[:-1]):
            self.invoke(11172, 'back')
            self.assertEqual(self.state['GridPath'], url)
            self.assertEqual(self.state['GridSort'], 'rating')
            self.assertEqual(self.state['GridOrder'], 'descending')
        self.assertFalse(self.state.get('GridHistory'))
        self.invoke(11172, 'next')
        self.info['Container.FolderPath'] = SOURCE + '&genre=comedy'
        self.invoke(10025, 'sort', '5')
        self.assertFalse(self.state.get('GridHistory'))

    def test_full_list_sort_is_applied_before_paging(self):
        self.info['Container.Property(Bingie.Sort)'] = 'all'
        source = SOURCE + '&filter=history%26family&page=4'
        self.info['Container.FolderPath'] = source
        self.invoke(10025, 'sort', '6')
        first = SOURCE + '&filter=history%26family&bingie_sort=rating.desc'
        self.assertEqual(self.state['GridPath'], first)
        self.assertEqual(self.state['GridSort'], 'none')
        self.info['Container(526).ListItem.FolderPath'] = first + '&page=2'
        self.invoke(11172, 'next')
        self.assertTrue(self.state['GridHistory'])
        self.invoke(11172, 'sort', '2')
        self.assertEqual(self.state['GridPath'], first.replace('rating.desc', 'title.asc'))
        self.assertFalse(self.state.get('GridHistory'))
        self.invoke(11172, 'sort', '1')
        self.assertEqual(self.state['GridPath'], source)
        self.assertFalse(self.state.get('GridHistory'))

    def test_mixed_capabilities_only_send_supported_sorts(self):
        self.info['Container.Property(Bingie.Sort)'] = 'rating'
        self.info['Container.FolderPath'] = SOURCE + '&new_page=3'
        self.invoke(10025, 'sort', '2')
        self.assertEqual(self.state['GridPath'], self.info['Container.FolderPath'])
        self.assertEqual(self.state['GridSort'], 'title')
        self.invoke(11172, 'sort', '7')
        self.assertEqual(self.state['GridPath'], SOURCE + '&bingie_sort=rating.asc')
        self.assertEqual(self.state['GridSort'], 'none')
        self.invoke(11172, 'sort', '1')
        self.assertEqual(self.state['GridPath'], self.info['Container.FolderPath'])

    def test_unknown_provider_does_not_get_rewritten(self):
        self.info['Container.Property(Bingie.Sort)'] = 'unknown'
        self.invoke(10025, 'sort', '6')
        self.assertEqual(self.state['GridScope'], 'page')
        self.assertEqual(self.state['GridPath'], SOURCE)
        self.assertEqual(self.state['GridSort'], 'rating')

    def test_ignore_other_windows_invalid_selections_and_external_pagers(self):
        for value in ('', '0', '1', '8', 'bad'):
            self.invoke(10025, 'sort', value)
        self.invoke(10000, 'sort', '2')
        self.info['Container.FolderPath'] = 'videodb://movies/titles/'
        self.invoke(10025, 'sort', '2')
        self.kodi.executebuiltin.assert_not_called()
        self.state['GridPath'] = SOURCE
        for target in (SOURCE, 'plugin://plugin.video.other/?page=2', 'https://example.org/?page=2'):
            self.info['Container(526).ListItem.FolderPath'] = target
            self.invoke(11172, 'next')
            self.assertEqual(self.state, {'GridPath': SOURCE})
