"""Build the Kodi File Manager source from published, checksummed release assets."""
import argparse
import json
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from string import Template
from zipfile import ZipFile, ZipInfo

from build_skin import checksum

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://glasgowm148.github.io/skin.bingie/'
RELEASES = 'https://github.com/glasgowm148/skin.bingie/releases/download/'
UPSTREAM = ('https://raw.githubusercontent.com/matke-84/repository.bingie/'
            '17b28087ea7113e9f02bd3709b0d7a92c39f8614/omega/')
COMPANION_ID = 'script.bingie.companion'
COMPANION_VERSION = '0.1.4'
COMPANION_URL = ('https://github.com/glasgowm148/bingie-companion/releases/download/'
                 f'v{COMPANION_VERSION}/{COMPANION_ID}-{COMPANION_VERSION}.zip')
COMPANION_SHA256 = '5fa8fb93484fd757105d06dd904018e4006b8c868563b03676427283e92e0cd5'
MANAGER_ID = 'service.kodi.addonadmin'
MANAGER_VERSION = '0.7.45'
MANAGER_URL = ('https://github.com/glasgowm148/kodi-manager/releases/download/'
               f'v{MANAGER_VERSION}/{MANAGER_ID}-{MANAGER_VERSION}.zip')
MANAGER_SHA256 = '79cd44fc01fd6137da92af13cce29c3a3e7063224c74ce4982de20adc0051ffb'
VOICE_FILE = 'kodivoice-0.1.2.apk'
VOICE_URL = ('https://github.com/glasgowm148/bingie-companion/releases/download/'
             f'v{COMPANION_VERSION}/{VOICE_FILE}')
VOICE_SHA256 = 'cc314db77ed3182b088759767cd701874ef4225c2ef67476ec51d91549df1772'
TMDB_ID = 'plugin.video.tmdb.bingie.helper'
TMDB_VERSION = '1.0.3.4'
TMDB_URL = ('https://github.com/glasgowm148/bingie-companion/releases/download/'
            f'tmdb-helper-v{TMDB_VERSION}/{TMDB_ID}-{TMDB_VERSION}.zip')
TMDB_SHA256 = '5095022f0a7432197886b88f1dd672e842823a460be5bb44a2ed9b0fd703e6d2'
# Keep the last package reachable for Kodi clients still using the previous index.
TMDB_PREVIOUS = '1.0.3.3'
TMDB_PREVIOUS_URL = ('https://github.com/glasgowm148/bingie-companion/releases/download/'
                     f'tmdb-helper-v{TMDB_PREVIOUS}/{TMDB_ID}-{TMDB_PREVIOUS}.zip')
TMDB_PREVIOUS_SHA256 = '431602e953e3f6bc07a4a0630835395a3be97553142952aa5c3f239537a04c52'
UPSTREAM_SHA256 = 'cd4269a1cf1e1cc0240152996c662f72a2b0b697d6d7ea5dcb11e714419fa541'
HELPERS = {
    'script.bingie.helper', 'script.bingie.toolbox',
    'script.bingie.widgets', 'script.module.bingie',
}


@dataclass(frozen=True)
class Channel:
    feed: str
    folder: str
    series: str
    gui: str
    minimum: str
    maximum: str
    repo_id: str
    name: str
    target: str
    previews: bool = False


# Kodi uses the xbmc.addon API version. Piers release candidates report 21.90.x.
OMEGA = Channel('omega', '', '2.0', '5.17.0', '21.0.0', '21.89.999',
                'repository.bingie.experience', 'Bingie Experience Repository', 'Kodi 21 Omega')
PIERS = Channel('piers', 'kodi-22-beta', '2.1', '5.18.0', '21.90.0', '22.89.999',
                'repository.bingie.experience.beta', 'Bingie Experience Beta Repository',
                'Kodi 22 Piers (beta)', True)


def versions(releases, channel):
    eligible = {}
    for release in releases:
        if release['draft'] or (release['prerelease'] and not channel.previews):
            continue
        tag = release['tag_name']
        if not re.fullmatch(r'v\d+\.\d+\.\d+\.\d+', tag) or not tag.startswith('v' + channel.series + '.'):
            continue
        eligible[tag[1:]] = release
    if not eligible:
        raise ValueError(f'No published release for {channel.feed}')
    # Keep one previous ZIP for clients with a cached index. Only index the newest.
    newest = sorted(eligible, key=lambda v: tuple(map(int, v.split('.'))), reverse=True)
    return [eligible[v] for v in newest[:2]]


def download(url, path):
    subprocess.run(['curl', '-q', '-fsSL', '--proto', '=https', '--retry', '3',
                    '--connect-timeout', '15', '--max-time', '180', '-o', str(path), url], check=True)


def write_hash(path):
    path.with_suffix(path.suffix + '.sha256').write_text(checksum(path) + '\n', encoding='ascii')


def write_index(folder, addons):
    folder.mkdir(parents=True, exist_ok=True)
    root = ET.Element('addons')
    root.extend(addons)
    path = folder / 'addons.xml'
    ET.ElementTree(root).write(path, encoding='utf-8', xml_declaration=True)
    write_hash(path)


def helpers(site, fetch):
    # The four unchanged helpers still come from Matke. Keep the updated
    # TMDb helper in the primary feed only. Do not offer upstream's
    # skin.bingie or its repository, which would compete with this fork.
    path = site / 'helpers' / 'addons.xml'
    path.parent.mkdir()
    fetch(UPSTREAM + 'addons.xml', path)
    if checksum(path) != UPSTREAM_SHA256:
        raise ValueError('Unexpected upstream index')
    addons = [addon for addon in ET.parse(path).getroot() if addon.get('id') in HELPERS]
    if len(addons) != len(HELPERS) or {a.get('id') for a in addons} != HELPERS:
        raise ValueError('Missing or duplicate Bingie helper')
    write_index(path.parent, addons)


def skin(release, channel, folder, fetch):
    version = release['tag_name'][1:]
    package = folder / f'skin.bingie-{version}.zip'
    sidecar = package.with_suffix('.zip.sha256')
    assets = {asset['name']: asset for asset in release['assets']}
    for path in (package, sidecar):
        asset = assets.get(path.name)
        if not asset or asset['state'] != 'uploaded':
            raise ValueError(f'Missing published asset {path.name}')
        fetch(f'{RELEASES}v{version}/{path.name}', path)
        if asset.get('digest') and asset['digest'] != 'sha256:' + checksum(path):
            raise ValueError(f'GitHub digest mismatch for {path.name}')
    if sidecar.read_text(encoding='ascii').split() != [checksum(package), package.name]:
        raise ValueError(f'Invalid release checksum for {package.name}')
    # Kodi's hashes endpoint serves the digest alone, even for an unmodified ZIP.
    write_hash(package)

    with ZipFile(package) as archive:
        manifest = ET.fromstring(archive.read('skin.bingie/addon.xml'))
        gui = manifest.find("./requires/import[@addon='xbmc.gui']")
        if (manifest.get('id') != 'skin.bingie' or manifest.get('version') != version or
                gui is None or gui.get('version') != channel.gui or
                manifest.find("./extension[@point='xbmc.gui.skin']") is None):
            raise ValueError(f'Wrong skin, version or Kodi API in {package.name}')
        return manifest


# With the default update policy Kodi prefers official packages, even if a
# third-party repository offers a higher version. Both official packages
# already implement the resource and autocomplete interfaces Bingie uses.
OFFICIAL = {
    'resource.images.studios.coloured': ('1.0.0', '0.0.24'),
    'plugin.program.autocompletion': ('2.1.3', '2.1.2'),
}


def for_kodi(folder, manifest):
    """Give a changed manifest its own version. Preserve all release files."""
    version = manifest.get('version')
    changed = False
    for key, (custom, official) in OFFICIAL.items():
        dependency = manifest.find(f"./requires/import[@addon='{key}']")
        if dependency is None or dependency.get('version') == official:
            continue
        if dependency.get('version') != custom:
            raise ValueError(f'Review the new {key} requirement before publishing')
        dependency.set('version', official)
        changed = True
    if not changed:
        return manifest

    revision = version + '+repo.1'
    manifest.set('version', revision)
    package = folder / f'skin.bingie-{revision}.zip'
    with ZipFile(folder / f'skin.bingie-{version}.zip') as source, ZipFile(package, 'w') as target:
        for entry in source.infolist():
            if entry.filename == 'skin.bingie/addon.xml':
                target.writestr(entry, ET.tostring(manifest, encoding='utf-8', xml_declaration=True))
            else:
                with source.open(entry) as src, target.open(entry, 'w') as dst:
                    shutil.copyfileobj(src, dst, length=1024 * 1024)
    write_hash(package)
    return manifest


def addon(feed, fetch, key, version, url, digest, name, required=()):
    """Publish the original reviewed ZIP and only its declared artwork."""
    folder = feed / key
    folder.mkdir()
    package = folder / f'{key}-{version}.zip'
    fetch(url, package)
    if checksum(package) != digest:
        raise ValueError(f'Unexpected {name} checksum')
    with ZipFile(package) as archive:
        manifest = ET.fromstring(archive.read(f'{key}/addon.xml'))
        if (manifest.get('id') != key or manifest.get('version') != version
                or manifest.findtext("./extension[@point='xbmc.python.pluginsource']/provides") != 'video'
                or any(f'{key}/{module}' not in archive.namelist() for module in required)):
            raise ValueError(f'Unexpected {name} manifest or missing module')
        for asset in manifest.findall("./extension[@point='xbmc.addon.metadata']/assets/*"):
            path = asset.text
            if not path or Path(path).is_absolute() or '..' in Path(path).parts or '\\' in path:
                raise ValueError('Invalid artwork path')
            dest = folder / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(archive.read(f'{key}/{path}'))
    write_hash(package)
    return manifest


def companion(feed, fetch):
    return addon(feed, fetch, COMPANION_ID, COMPANION_VERSION, COMPANION_URL,
                 COMPANION_SHA256, 'Bingie Companion')


def manager(feed, fetch):
    entry = 'resources/lib/service.py'
    manifest = addon(feed, fetch, MANAGER_ID, MANAGER_VERSION, MANAGER_URL,
                     MANAGER_SHA256, 'Kodi Manager', (entry,))
    if manifest.find(f"./extension[@point='xbmc.service'][@library='{entry}']") is None:
        raise ValueError('Missing Kodi Manager service')
    return manifest


def voice(site, fetch):
    """Expose the signed Android download outside Kodi's add-on indexes."""
    folder = site / 'voice'
    folder.mkdir()
    package = folder / VOICE_FILE
    fetch(VOICE_URL, package)
    if checksum(package) != VOICE_SHA256:
        raise ValueError('Unexpected Android voice app checksum')
    write_hash(package)
    page = Template((ROOT / 'repository/voice.html').read_text(encoding='utf-8'))
    html = page.substitute(FILE=VOICE_FILE, BYTES=package.stat().st_size, SHA256=VOICE_SHA256)
    (folder / 'index.html').write_text(html, encoding='utf-8')


def tmdb_helper(feed, fetch):
    """Use the same repository ID so a 1.0.3 install can update in place."""
    modules = [f'resources/tmdbbingiehelper/lib/items/{module}.py'
               for module in ('grid_order', 'tv_info')]
    manifest = addon(feed, fetch, TMDB_ID, TMDB_VERSION, TMDB_URL, TMDB_SHA256, 'TMDb helper', modules)
    folder = feed / TMDB_ID
    previous = folder / f'{TMDB_ID}-{TMDB_PREVIOUS}.zip'
    fetch(TMDB_PREVIOUS_URL, previous)
    if checksum(previous) != TMDB_PREVIOUS_SHA256:
        raise ValueError('Unexpected previous TMDb helper checksum')
    write_hash(previous)
    return manifest


def installer(channel, site):
    template = (ROOT / 'repository/addon.xml.in').read_text(encoding='utf-8')
    xml = template.format(site=SITE, upstream=UPSTREAM, **vars(channel)).encode('utf-8')
    addon = ET.fromstring(xml)
    dest = site / channel.feed / channel.repo_id
    dest.mkdir()
    package = dest / f"{channel.repo_id}-{addon.get('version')}.zip"
    with ZipFile(package, 'w') as archive:
        entry = ZipInfo(channel.repo_id + '/addon.xml', (2026, 1, 1, 0, 0, 0))
        entry.external_attr = 0o100644 << 16
        archive.writestr(entry, xml)
    write_hash(package)
    listing = site / channel.folder
    listing.mkdir(exist_ok=True)
    shutil.copyfile(package, listing / package.name)
    return addon, package.name


def add_previews(manifest, channel, folder):
    """Serve previews on the repository information screen without changing the ZIP."""
    assets = manifest.find("./extension[@point='xbmc.addon.metadata']/assets")
    if assets is None or assets.find('screenshot') is not None:
        return
    sources = (ROOT / 'repository/previews' / f'{channel.feed}-home.jpg',
               ROOT / 'repository/previews' / f'{channel.feed}-menu.jpg',
               ROOT / 'docs/screenshots/experience-options.png')
    dest = folder / 'resources'
    dest.mkdir(exist_ok=True)
    for source in sources:
        shutil.copyfile(source, dest / source.name)
        ET.SubElement(assets, 'screenshot').text = 'resources/' + source.name


def build(releases, site, fetch=download):
    # Never package an old build, the checkout, or a directory of cached downloads.
    site.mkdir(parents=True, exist_ok=False)
    helpers(site, fetch)
    voice(site, fetch)
    template = Template((ROOT / 'repository/index.html').read_text(encoding='utf-8'))
    for channel in (OMEGA, PIERS):
        feed = site / channel.feed
        folder = feed / 'skin.bingie'
        folder.mkdir(parents=True)
        selected = versions(releases, channel)
        packages = [for_kodi(folder, skin(release, channel, folder, fetch)) for release in selected]
        current = packages[0]
        version = current.get('version')
        with ZipFile(folder / f'skin.bingie-{version}.zip') as archive:
            for art in ('resources/icon.png', 'resources/fanart.jpg'):
                path = folder / art
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(archive.read('skin.bingie/' + art))
        add_previews(current, channel, folder)
        repo, filename = installer(channel, site)
        write_index(feed, [repo, current, companion(feed, fetch), tmdb_helper(feed, fetch),
                           manager(feed, fetch)])
        # Kodi reads the unformatted byte count after each link in the directory listing.
        page = template.substitute(
            FILE=filename, BYTES=(site / channel.folder / filename).stat().st_size,
            VERSION=version, NAME=channel.name, TARGET=channel.target,
            FOLDER=f'Open <strong>{channel.folder}</strong>. ' if channel.folder else '',
            VOICE='voice/' if channel == OMEGA else SITE + 'voice/',
            OTHER=(f'<a href="{PIERS.folder}/">{PIERS.folder}/</a> · Kodi 22 only'
                   if channel == OMEGA else 'Beta · Skin Shortcuts v3 starts with a new layout.'))
        (site / channel.folder / 'index.html').write_text(page, encoding='utf-8')
        print(f'{channel.target}: {filename} -> skin.bingie {version}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('releases', type=Path, help='GitHub releases API JSON array')
    parser.add_argument('site', type=Path, help='New directory for the Pages artifact')
    args = parser.parse_args()
    build(json.loads(args.releases.read_text(encoding='utf-8')), args.site)
