"""Create a deterministic skin ZIP without profiles, secrets or development files."""
import hashlib
import os
import shutil
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = {'1080i', 'colors', 'extras', 'fonts', 'language', 'media', 'playlists', 'resources', 'shortcuts'}


def checksum(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def build(destination=None):
    addon = ET.parse(ROOT / 'addon.xml').getroot()
    target = Path(destination or ROOT / 'dist')
    target.mkdir(parents=True, exist_ok=True)
    target = target / (addon.get('id') + '-' + addon.get('version') + '.zip')
    entries = []
    for path in sorted(ROOT.rglob('*')):
        relative = path.relative_to(ROOT)
        if not (relative.parts[0] in RUNTIME or relative.as_posix() in {'addon.xml', 'LICENSE'}):
            continue
        # Skin Shortcuts writes profile-specific menu actions into the installed skin.
        if relative.name == 'script-skinshortcuts-includes.xml':
            continue
        if path.is_symlink() or any(part.startswith('.') for part in relative.parts):
            raise ValueError('Linked/hidden artifact in runtime tree: ' + str(relative))
        if not path.is_file():
            continue
        if '__pycache__' in relative.parts or path.suffix.lower() in {'.pyc', '.db', '.log', '.key'}:
            raise ValueError('Private/development artifact in runtime tree: ' + str(relative))
        entries.append((path, relative))
    # A failed build must not replace the last complete release ZIP.
    with tempfile.TemporaryDirectory(dir=target.parent) as temporary:
        staged = Path(temporary) / target.name
        with ZipFile(staged, 'w', ZIP_DEFLATED) as archive:
            for path, relative in entries:
                info = ZipInfo(addon.get('id') + '/' + relative.as_posix(), (2026, 1, 1, 0, 0, 0))
                info.compress_type = ZIP_DEFLATED
                info.external_attr = 0o100644 << 16
                info.file_size = path.stat().st_size
                with path.open('rb') as source, archive.open(info, 'w') as output:
                    shutil.copyfileobj(source, output, length=1024 * 1024)
        # A published version number must always name the same bytes.
        digest = checksum(staged)
        if target.exists() and checksum(target) != digest:
            raise ValueError('%s already exists with different contents; bump the addon.xml version' % target.name)
        sidecar = staged.with_suffix('.zip.sha256')
        sidecar.write_text(digest + '  ' + target.name + '\n')
        os.replace(staged, target)
        os.replace(sidecar, target.with_suffix('.zip.sha256'))
    return target


if __name__ == '__main__':
    from check_skin import check
    check()
    print(build())
