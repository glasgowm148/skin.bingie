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
