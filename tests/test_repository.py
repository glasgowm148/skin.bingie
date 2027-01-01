"""Exercise the actual File Manager links and metadata without publishing anything."""
import hashlib
import io
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import build_repository as repo


def release(version, preview=False, draft=False):
    name = f'skin.bingie-{version}.zip'
    return {'tag_name': 'v' + version, 'prerelease': preview, 'draft': draft,
            'assets': [{'name': name + suffix, 'state': 'uploaded'} for suffix in ('', '.sha256')]}


def package(version, gui, key='skin.bingie', dependencies=''):
    output = io.BytesIO()
    with ZipFile(output, 'w') as archive:
        archive.writestr('skin.bingie/addon.xml', f"""
            <addon id="{key}" version="{version}">
              <requires><import addon="xbmc.gui" version="{gui}"/>{dependencies}</requires>
              <extension point="xbmc.gui.skin"/>
            </addon>""")
        for name in ('icon.png', 'fanart.jpg'):
            archive.writestr('skin.bingie/resources/' + name, name)
    return output.getvalue()


class RepositoryTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.releases = [release('2.0.2.9'), release('2.1.0.8', preview=True),
                         release('2.0.2.11', preview=True), release('2.0.2.12', draft=True)]
        helpers = sorted(repo.HELPERS | set(repo.OFFICIAL) | {repo.TMDB_ID, 'skin.bingie', 'repository.bingie', 'screensaver.bingie'})
        xml = ('<addons>' + ''.join(f'<addon id="{key}"/>' for key in helpers) + '</addons>').encode()
        self.files = {repo.UPSTREAM + 'addons.xml': xml}
        digest = patch.object(repo, 'UPSTREAM_SHA256', hashlib.sha256(xml).hexdigest())
        digest.start()
        self.addCleanup(digest.stop)
        self.add_skin('2.0.2.9', package('2.0.2.9', '5.17.0'))
        self.add_skin('2.1.0.8', package('2.1.0.8', '5.18.0'))

        companion = io.BytesIO()
        with ZipFile(companion, 'w') as archive:
            archive.writestr(f'{repo.COMPANION_ID}/addon.xml', f"""
                <addon id="{repo.COMPANION_ID}" version="{repo.COMPANION_VERSION}">
                  <extension point="xbmc.python.pluginsource"><provides>video</provides></extension>
                </addon>""")
        self.files[repo.COMPANION_URL] = companion.getvalue()
        pin = patch.object(repo, 'COMPANION_SHA256', hashlib.sha256(companion.getvalue()).hexdigest())
        pin.start()
        self.addCleanup(pin.stop)

        manager = io.BytesIO()
        with ZipFile(manager, 'w') as archive:
            archive.writestr(f'{repo.MANAGER_ID}/addon.xml', f"""
                <addon id="{repo.MANAGER_ID}" version="{repo.MANAGER_VERSION}">
                  <extension point="xbmc.service" library="resources/lib/service.py"/>
                  <extension point="xbmc.python.pluginsource"><provides>video</provides></extension>
                  <extension point="xbmc.addon.metadata"><assets><icon>resources/icon.png</icon></assets></extension>
                </addon>""")
            archive.writestr(f'{repo.MANAGER_ID}/resources/lib/service.py', b'')
            archive.writestr(f'{repo.MANAGER_ID}/resources/icon.png', b'Manager icon')
        self.files[repo.MANAGER_URL] = manager.getvalue()
        self.files[repo.VOICE_URL] = b'Android app'
        for key, url in (('MANAGER_SHA256', repo.MANAGER_URL), ('VOICE_SHA256', repo.VOICE_URL)):
            pin = patch.object(repo, key, hashlib.sha256(self.files[url]).hexdigest())
            pin.start()
            self.addCleanup(pin.stop)

        helper = io.BytesIO()
        with ZipFile(helper, 'w') as archive:
            archive.writestr(f'{repo.TMDB_ID}/addon.xml', f"""
                <addon id="{repo.TMDB_ID}" version="{repo.TMDB_VERSION}">
                    <extension point="xbmc.python.pluginsource"><provides>video</provides></extension>
                    <extension point="xbmc.addon.metadata"><assets><icon>icon.png</icon></assets></extension>
                </addon>""")
            archive.writestr(f'{repo.TMDB_ID}/icon.png', b'icon')
            archive.writestr(f'{repo.TMDB_ID}/resources/tmdbbingiehelper/lib/items/grid_order.py', b'')
            archive.writestr(f'{repo.TMDB_ID}/resources/tmdbbingiehelper/lib/items/tv_info.py', b'')
        self.files[repo.TMDB_URL] = helper.getvalue()
        digest = patch.object(repo, 'TMDB_SHA256', hashlib.sha256(helper.getvalue()).hexdigest())
        digest.start()
        self.addCleanup(digest.stop)

        self.files[repo.TMDB_PREVIOUS_URL] = b'previous helper package'
        old_hash = hashlib.sha256(self.files[repo.TMDB_PREVIOUS_URL]).hexdigest()
        previous = patch.object(repo, 'TMDB_PREVIOUS_SHA256', old_hash)
        previous.start()
        self.addCleanup(previous.stop)

    def add_skin(self, version, data):
        name = f'skin.bingie-{version}.zip'
        url = f'{repo.RELEASES}v{version}/{name}'
        self.files[url] = data
        self.files[url + '.sha256'] = f'{hashlib.sha256(data).hexdigest()}  {name}\n'.encode()

    def fetch(self, url, path):
        path.write_bytes(self.files[url])

    def test_release_order_and_channels(self):
        releases = self.releases + [release('2.0.2.10'), release('2.1.0.9'), release('2.0.2.9-rc')]
        self.assertEqual([r['tag_name'] for r in repo.versions(releases, repo.OMEGA)],
                         ['v2.0.2.10', 'v2.0.2.9'])
        self.assertEqual(repo.versions(releases, repo.PIERS)[0]['tag_name'], 'v2.1.0.9')
        with self.assertRaises(ValueError):
            repo.versions(self.releases[1:], repo.OMEGA)

    def test_install_docs_match_the_file_manager_source(self):
        site = self.base / 'site'
        repo.build(self.releases, site, self.fetch)
        readme = (repo.ROOT / 'README.md').read_text(encoding='utf-8')
        guide = repo.ROOT / 'docs/getting-started.md'
        self.assertIn('](docs/getting-started.md)', readme)
        for page in (repo.ROOT / 'README.md', guide):
            text = page.read_text(encoding='utf-8')
            self.assertIn(f'`{repo.SITE}`', text, page)
            for link in re.findall(r'\]\(([^)\s:#]+)(?:#[^)]*)?\)', text):
                self.assertTrue((page.parent / link).exists(), f'{page.name} links to {link}')
        for channel in (repo.OMEGA, repo.PIERS):
            folder = site / channel.folder
            installer, = folder.glob('*.zip')
            self.assertIn(installer.name, readme)
            target = channel.folder + '/' if channel.folder else installer.name
            self.assertIn(f']({repo.SITE}{target})', readme)
            listing = (folder / 'index.html').read_text(encoding='utf-8')
            self.assertIn('href="https://github.com/glasgowm148/skin.bingie/blob/main/docs/getting-started.md"',
                          listing)

    def test_file_manager_and_updates(self):
        old, site = self.base / 'old', self.base / 'site'
        repo.build(self.releases, old, self.fetch)
        self.add_skin('2.0.2.10', package('2.0.2.10', '5.17.0'))
        repo.build(self.releases + [release('2.0.2.10')], site, self.fetch)
        self.assertIn('<a href="kodi-22-beta/">kodi-22-beta/</a>', (site / 'index.html').read_text())
        self.assertNotEqual((site / 'omega/addons.xml.sha256').read_bytes(),
                            (old / 'omega/addons.xml.sha256').read_bytes())
        self.assertEqual((site / 'piers/addons.xml.sha256').read_bytes(),
                         (old / 'piers/addons.xml.sha256').read_bytes())
        self.assertEqual((site / 'omega/skin.bingie/skin.bingie-2.0.2.9.zip').read_bytes(),
                         (old / 'omega/skin.bingie/skin.bingie-2.0.2.9.zip').read_bytes())
        for channel, version in ((repo.OMEGA, '2.0.2.10'), (repo.PIERS, '2.1.0.8')):
            # Kodi requires a literal relative filename as both the href and the visible label.
            listing = (site / channel.folder / 'index.html').read_text()
            self.assertIn('Program add-ons → Bingie Companion', listing)
            name, = re.findall(r'<a href="([^"/]+\.zip)">\1</a>.+', listing)
            installer = site / channel.folder / name
            self.assertIn(f'</a> <small> {installer.stat().st_size} bytes</small>', listing)
            self.assertEqual(installer.read_bytes(), (old / channel.folder / name).read_bytes())
            with ZipFile(installer) as archive:
                manifest = ET.fromstring(archive.read(channel.repo_id + '/addon.xml'))
            dirs = manifest.findall("./extension[@point='xbmc.addon.repository']/dir")
            self.assertEqual(len(dirs), 2)
            for source in dirs:
                self.assertEqual((source.get('minversion'), source.get('maxversion')),
                                 (channel.minimum, channel.maximum))
                self.assertEqual(source.find('checksum').get('verify'), 'sha256')
                index = site / source.findtext('info').removeprefix(repo.SITE)
                digest = site / source.findtext('checksum').removeprefix(repo.SITE)
                self.assertEqual(hashlib.sha256(index.read_bytes()).hexdigest(), digest.read_text().strip())
            self.assertEqual(dirs[1].findtext('datadir'), repo.UPSTREAM)
            self.assertEqual({a.get('id') for a in ET.parse(index).getroot()}, repo.HELPERS)
            self.assertEqual(dirs[0].findtext('hashes'), 'sha256')
            data = site / dirs[0].findtext('datadir').removeprefix(repo.SITE)
            addons = ET.parse(data / 'addons.xml').getroot()
            self.assertEqual([a.get('id') for a in addons], [
                channel.repo_id, 'skin.bingie', repo.COMPANION_ID, repo.TMDB_ID, repo.MANAGER_ID])
            self.assertEqual(addons[4].get('version'), repo.MANAGER_VERSION)
            self.assertEqual((data / repo.MANAGER_ID / 'resources/icon.png').read_bytes(), b'Manager icon')
            self.assertIsNone(addons[1].find(f"requires/import[@addon='{repo.MANAGER_ID}']"))
            self.assertIn('Skin settings → Companion setup', listing)
            self.assertIn('Services → Kodi Manager', listing)
            self.assertNotIn(repo.TMDB_ID, repo.HELPERS)
            self.assertEqual(addons[3].get('version'), repo.TMDB_VERSION)
            prior = data / repo.TMDB_ID / f'{repo.TMDB_ID}-{repo.TMDB_PREVIOUS}.zip'
            self.assertEqual(prior.read_bytes(), self.files[repo.TMDB_PREVIOUS_URL])
            self.assertEqual(prior.with_suffix('.zip.sha256').read_text().strip(), repo.TMDB_PREVIOUS_SHA256)
            self.assertEqual((data / repo.TMDB_ID / 'icon.png').read_bytes(), b'icon')
            self.assertEqual(addons[2].get('version'), repo.COMPANION_VERSION)
            self.assertIsNone(addons[1].find(f"requires/import[@addon='{repo.COMPANION_ID}']"))
            self.assertEqual(addons[1].get('version'), version)
            for addon in addons:
                key = addon.get('id')
                path = data / key / f"{key}-{addon.get('version')}.zip"
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),
                                 path.with_suffix('.zip.sha256').read_text().strip())
            self.assertEqual((data / channel.repo_id / name).read_bytes(), installer.read_bytes())

    def test_repository_previews_match_their_channel_and_are_not_duplicated(self):
        for channel in (repo.OMEGA, repo.PIERS):
            folder = self.base / channel.feed
            folder.mkdir()
            manifest = ET.fromstring("""<addon id="skin.bingie">
              <extension point="xbmc.addon.metadata"><assets><icon>resources/icon.png</icon></assets></extension>
            </addon>""")
            repo.add_previews(manifest, channel, folder)
            assets = manifest.find('extension/assets')
            self.assertEqual(assets.findtext('icon'), 'resources/icon.png')
            paths = [e.text for e in assets.findall('screenshot')]
            self.assertEqual(paths, [f'resources/{channel.feed}-home.jpg',
                                     f'resources/{channel.feed}-menu.jpg',
                                     'resources/experience-options.png'])
            for filename in paths:
                self.assertTrue((folder / filename).is_file())
            repo.add_previews(manifest, channel, folder)
            self.assertEqual([e.text for e in assets.findall('screenshot')], paths)

    def test_repository_revision_only_changes_official_minimums(self):
        data = package('2.0.2.9', '5.17.0', dependencies=(
            '<import addon="plugin.program.autocompletion" version="2.1.3"/>'
            '<import addon="resource.images.studios.coloured" version="1.0.0"/>'
            '<import addon="script.skinshortcuts" version="2.0.3"/>'))
        self.add_skin('2.0.2.9', data)
        site = self.base / 'revision'
        repo.build(self.releases, site, self.fetch)
        folder = site / 'omega' / 'skin.bingie'
        self.assertEqual((folder / 'skin.bingie-2.0.2.9.zip').read_bytes(), data)
        index = ET.parse(folder.parent / 'addons.xml').find("addon[@id='skin.bingie']")
        self.assertEqual(index.get('version'), '2.0.2.9+repo.1')
        revision = folder / 'skin.bingie-2.0.2.9+repo.1.zip'
        self.assertEqual(hashlib.sha256(revision.read_bytes()).hexdigest(),
                         revision.with_suffix('.zip.sha256').read_text().strip())
        with ZipFile(io.BytesIO(data)) as original, ZipFile(revision) as updated:
            self.assertEqual(original.namelist(), updated.namelist())
            for name in original.namelist():
                if name != 'skin.bingie/addon.xml':
                    self.assertEqual(original.read(name), updated.read(name))
            manifest = ET.fromstring(updated.read('skin.bingie/addon.xml'))
            self.assertEqual(ET.tostring(manifest), ET.tostring(index))
        imports = {i.get('addon'): i.get('version') for i in index.findall('requires/import')}
        self.assertEqual(imports, {'xbmc.gui': '5.17.0', 'plugin.program.autocompletion': '2.1.2',
                                   'resource.images.studios.coloured': '0.0.24',
                                   'script.skinshortcuts': '2.0.3'})
        self.assertFalse(repo.HELPERS.intersection(repo.OFFICIAL))
        index.find("requires/import[@addon='plugin.program.autocompletion']").set('version', '3.0.0')
        with self.assertRaisesRegex(ValueError, 'Review'):
            repo.for_kodi(folder, index)

    def test_rejects_changed_or_misidentified_companion(self):
        with patch.object(repo, 'COMPANION_VERSION', '2.0.0'):
            with self.assertRaisesRegex(ValueError, 'Companion manifest'):
                repo.companion(self.base, self.fetch)
        self.files[repo.COMPANION_URL] += b'changed'
        other = self.base / 'other'
        other.mkdir()
        with self.assertRaisesRegex(ValueError, 'Companion checksum'):
            repo.companion(other, self.fetch)

    def test_voice_download_is_separate_from_the_repository_installers(self):
        site = self.base / 'site'
        repo.build(self.releases, site, self.fetch)
        self.assertIn('<a href="voice/">voice/</a>', (site / 'index.html').read_text())
        self.assertIn(f'href="{repo.SITE}voice/"', (site / 'kodi-22-beta/index.html').read_text())
        page = (site / 'voice/index.html').read_text()
        self.assertIn(f'<a href="{repo.VOICE_FILE}">{repo.VOICE_FILE}</a>', page)
        self.assertIn(repo.VOICE_SHA256, page)
        for label in ('Enable writes', 'Allow LAN access', 'Auth token', 'Save on this TV'):
            self.assertIn(label, page)
        self.assertIn(f'</a> <small> {len(self.files[repo.VOICE_URL])} bytes</small>', page)
        self.assertEqual((site / 'voice' / repo.VOICE_FILE).read_bytes(), self.files[repo.VOICE_URL])
        self.assertEqual(list((site / 'voice').glob('*.zip')), [])

    def test_rejects_wrong_manager_or_unverified_downloads(self):
        with patch.object(repo, 'MANAGER_VERSION', '1.0.0'):
            with self.assertRaisesRegex(ValueError, 'Manager manifest'):
                repo.manager(self.base, self.fetch)
        for func, url in ((repo.manager, repo.MANAGER_URL), (repo.voice, repo.VOICE_URL)):
            dest = self.base / func.__name__
            dest.mkdir()
            self.files[url] += b'changed'
            with self.assertRaisesRegex(ValueError, 'checksum'):
                func(dest, self.fetch)

    def test_rejects_corrupt_helper_for_a_cached_index(self):
        self.files[repo.TMDB_PREVIOUS_URL] += b'corrupt'
        with self.assertRaisesRegex(ValueError, 'previous TMDb helper checksum'):
            repo.tmdb_helper(self.base, self.fetch)

    def test_rejects_other_helper_versions_or_corrupt_downloads(self):
        with patch.object(repo, 'TMDB_VERSION', '2.0.0'):
            with self.assertRaisesRegex(ValueError, 'helper manifest'):
                repo.tmdb_helper(self.base, self.fetch)
        self.files[repo.TMDB_URL] += b'changed'
        other = self.base / 'other'
        other.mkdir()
        with self.assertRaisesRegex(ValueError, 'helper checksum'):
            repo.tmdb_helper(other, self.fetch)

    def test_invalid_packages_fail_publication(self):
        for data in (package('2.0.2.8', '5.17.0'), package('2.0.2.9', '5.18.0'),
                     package('2.0.2.9', '5.17.0', 'other')):
            self.add_skin('2.0.2.9', data)
            with self.assertRaisesRegex(ValueError, 'Wrong skin'):
                repo.skin(self.releases[0], repo.OMEGA, self.base, self.fetch)

    def test_integrity(self):
        release = self.releases[0]
        with self.assertRaisesRegex(ValueError, 'Missing published asset'):
            repo.skin(dict(release, assets=[]), repo.OMEGA, self.base, self.fetch)
        key = repo.RELEASES + 'v2.0.2.9/skin.bingie-2.0.2.9.zip'
        self.files[key] += b'changed'
        with self.assertRaisesRegex(ValueError, 'checksum'):
            repo.skin(release, repo.OMEGA, self.base, self.fetch)
        release['assets'][0]['digest'] = 'sha256:' + '0' * 64
        with self.assertRaisesRegex(ValueError, 'GitHub digest'):
            repo.skin(release, repo.OMEGA, self.base, self.fetch)
        self.files[repo.UPSTREAM + 'addons.xml'] += b' '
        with self.assertRaisesRegex(ValueError, 'upstream index'):
            repo.helpers(self.base, self.fetch)
