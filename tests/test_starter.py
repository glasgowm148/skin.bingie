"""Protect the first-run boundary and keep all public network cards browsable."""
from pathlib import Path
import re
import unittest
from urllib.parse import parse_qs, urlsplit
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
XML = ROOT / '1080i'


class StarterTests(unittest.TestCase):
    def test_existing_profiles_keep_their_defaults(self):
        xml = ET.parse(XML / 'IncludesDefaultSkinSettings.xml')
        guard = xml.findtext("expression[@name='BingieNewProfile']")
        self.assertEqual(guard.split(' + '), [
            '!Skin.HasSetting(HomeMenuDefaults46)', '!Skin.HasSetting(BingieFirstStartupDone)',
            '!Skin.HasSetting(BingieSecondStartupDone)'])
        actions = xml.findall("include[@name='DefaultSkinSettingsValues']/onload")
        marker = next(i for i, node in enumerate(actions) if node.text == 'Skin.SetBool(HomeMenuDefaults46)')
        for name in ('BingieStarterRows', 'BingieStreamingNetworks', 'DisableSpotlightContent', 'EnableRatings'):
            action, = (a for a in actions if a.text == f'Skin.SetBool({name})')
            self.assertLess(actions.index(action), marker)
            self.assertEqual(action.get('condition'), '$EXP[BingieNewProfile]')
        limits = {n.text: n.get('condition') for n in actions if n.text.startswith('Skin.SetString(WidgetsGlobalLimit,')}
        self.assertEqual(limits['Skin.SetString(WidgetsGlobalLimit,40)'], '$EXP[BingieNewProfile]')
        self.assertIn('!$EXP[BingieNewProfile]', limits['Skin.SetString(WidgetsGlobalLimit,25)'])

    def test_public_networks_are_local_cards_and_only_open_on_select(self):
        controls = ET.parse(XML / 'IncludesStreamingNetworks.xml')
        cards = controls.findall(".//control[@id='6051']/content/item")
        self.assertEqual([c.findtext('label') for c in cards], [
            'AMC+', 'Apple TV+', 'Crunchyroll', 'Disney+', 'HBO', 'Hulu', 'MGM+', 'Netflix',
            'Paramount+', 'Peacock', 'Prime Video', 'Starz'])
        destinations = set()
        for card in cards:
            click, = card.findall('onclick')
            url = re.fullmatch(r'ActivateWindow\(Videos,"([^"]+)",return\)', click.text).group(1)
            parts = urlsplit(url)
            self.assertEqual((parts.scheme, parts.netloc), ('plugin', 'plugin.video.tmdb.bingie.helper'))
            params = parse_qs(parts.query)
            self.assertEqual(params['info'], ['trakt_userlist'])
            self.assertNotIn('widget', params)
            self.assertNotIn('me', params['user_slug'])
            destinations.add((params['user_slug'][0], params['list_slug'][0]))
            icon = card.findtext('icon')
            self.assertTrue(icon.startswith('special://skin/extras/networks/'))
            self.assertTrue((ROOT / icon[len('special://skin/'):]).read_bytes().startswith(b'\x89PNG'))
        self.assertEqual(len(destinations), len(cards))
        self.assertFalse(controls.findall('.//onload'))
        self.assertFalse(controls.findall('.//content[@target]'))

    def test_independent_network_switch(self):
        buttons = ET.parse(XML / 'IncludesSkinSettings.xml')
        button = buttons.find(".//control[@id='31621']")
        self.assertEqual(button.findtext('selected'), 'Skin.HasSetting(BingieStreamingNetworks)')
        self.assertEqual([n.text for n in button.findall('onclick')], ['Skin.ToggleSetting(BingieStreamingNetworks)'])

    def test_public_personal_and_library_paths_do_not_overlap(self):
        paths = ET.parse(XML / 'IncludesPaths.xml')
        self.assertEqual(paths.findtext("expression[@name='BingieStarterOnline']"),
                         'Skin.HasSetting(BingieStarterRows) + !Library.HasContent(Movies) + !Library.HasContent(TVShows)')
        self.assertEqual(paths.findtext("expression[@name='BingieStarterTrakt']"),
                         '$EXP[BingieStarterOnline] + !Skin.HasSetting(BingieHideTraktRows) '
                         '+ !String.IsEmpty(Window(Home).Property(TMDbBingieHelper.TraktIsAuth))')
        variables = {v.get('name'): v for v in paths.findall('variable')}
        public = '$EXP[BingieStarterOnline]'
        personal = '$EXP[BingieStarterTrakt]'

        def choices(name, suffix):
            return [(v.get('condition'), v.text) for v in variables[name + suffix]
                    if v.get('condition') in (personal, public)]

        for name in variables:
            if not name.startswith('Def') or not name.endswith('Content'):
                continue
            prefix = name[:-len('Content')]
            routes = choices(prefix, 'Content')
            if not routes:
                continue
            labels = choices(prefix, 'Name')
            self.assertEqual([c for c, _ in routes], [c for c, _ in labels], name)
            self.assertGreater(len(variables[name]), len(routes), name)
            for condition, value in routes:
                route = variables[value[5:-1]].findtext('value')
                self.assertTrue(route.startswith('plugin://plugin.video.tmdb.bingie.helper/'))
                info = parse_qs(urlsplit(route).query)['info'][0]
                if condition == public:
                    self.assertIn(info, ('trakt_trending', 'trakt_popular', 'trakt_userlist'))

        home = [choices('DefWidget' + str(n or ''), 'Content') for n in range(6)]
        for mode, expected in (
            (public, ['NewMovies', 'NewShows', 'TrendingMovies', 'TrendingShows', 'PopularMovies', 'PopularShows']),
            (personal, ['ContinueShows', 'ContinueMovies', 'NewMovies', 'NewShows', 'TrendingMovies', 'TrendingShows'])
        ):
            selected = [next(path for condition, path in row if condition in (mode, public)) for row in home]
            self.assertEqual(selected, [f'$VAR[Starter{key}]' for key in expected])
