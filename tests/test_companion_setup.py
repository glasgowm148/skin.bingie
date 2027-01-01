import runpy
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
COMPANION = 'script.bingie.companion'
MANAGER = 'service.kodi.addonadmin'


class CompanionSetupTest(unittest.TestCase):
    def run_setup(self, choice, *, enabled=(), disabled=(), decline=()):
        state = set(enabled)
        calls = []

        def visible(query):
            condition, addon = query[:-1].split('(')
            return addon in state or (condition == 'System.HasAddon' and addon in disabled)

        def execute(command, wait=False):
            calls.append((command, wait))
            addon = command.split('(')[1][:-1]
            if wait and addon not in decline:
                state.add(addon)

        kodi = Mock(getCondVisibility=visible, executebuiltin=execute)
        with patch.dict(sys.modules, xbmc=kodi), patch.object(sys, 'argv', ['companion_setup.py', choice]):
            runpy.run_path(str(ROOT / 'extras/companion_setup.py'), run_name='__main__')
        return calls

    def test_only_explicit_choices_install_and_cancel_stops_pair(self):
        first = (f'InstallAddon({COMPANION})', True)
        second = (f'InstallAddon({MANAGER})', True)
        self.assertEqual(self.run_setup('both'), [first, second])
        self.assertEqual(self.run_setup('both', decline=[COMPANION]), [first])
        self.assertEqual(self.run_setup('companion'), [first])
        self.assertEqual(self.run_setup('manager'), [second])
        self.assertEqual(self.run_setup('unlisted.addon'), [])

    def test_existing_addons_are_not_reinstalled(self):
        both = [COMPANION, MANAGER]
        self.assertEqual(self.run_setup('both', enabled=both), [])
        self.assertEqual(self.run_setup('both', enabled=[MANAGER], disabled=[COMPANION]),
                         [(f'EnableAddon({COMPANION})', True)])
        self.assertEqual(self.run_setup('manager', enabled=both), [(f'Addon.OpenSettings({MANAGER})', False)])

    def test_no_dependencies_or_automatic_actions(self):
        manifest = ET.parse(ROOT / 'addon.xml')
        for key in (COMPANION, MANAGER):
            self.assertIsNone(manifest.find(f"requires/import[@addon='{key}']"))
        menu = ET.parse(ROOT / '1080i/IncludesSkinSettings.xml')
        self.assertEqual(menu.findtext(".//control[@id='11740']/onclick"), 'ActivateWindow(1174)')
        setup = ET.parse(ROOT / '1080i/Custom_1174_CompanionSetup.xml')
        self.assertIsNone(setup.find('onload'))
        self.assertEqual(setup.getroot().get('type'), 'dialog')
        self.assertEqual(setup.findtext('.//onback'), 'Dialog.Close(1174)')
        for node in setup.iter():
            if 'companion_setup.py' in (node.text or ''):
                self.assertEqual(node.tag, 'onclick')
        self.assertTrue((ROOT / 'extras/media/companion-voice.png').is_file())
        definitions = ET.parse(ROOT / '1080i/IncludesExperience.xml')
        self.assertEqual(definitions.findtext("expression[@name='CompanionVoiceSetup']"),
                         'System.Platform.Android + $EXP[CompanionsReady]')
        for key in ('14', '15'):
            self.assertEqual(setup.findtext(f".//control[@id='{key}']/visible"), '$EXP[CompanionVoiceSetup]')

    def test_remote_skips_descriptions_and_hidden_voice_actions(self):
        setup = ET.parse(ROOT / '1080i/Custom_1174_CompanionSetup.xml')
        for voice, ids in ((False, ['11', '12', '13']), (True, ['11', '12', '13', '14', '15'])):
            condition = ('$EXP' if voice else '!$EXP') + '[CompanionVoiceSetup]'
            for i, key in enumerate(ids):
                for direction, offset in (('onup', -1), ('ondown', 1)):
                    actions = setup.findall(f".//control[@id='{key}']/{direction}")
                    targets = [n.text for n in actions if n.get('condition') in (None, condition)]
                    self.assertEqual(targets, [ids[(i + offset) % len(ids)]])
