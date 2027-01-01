"""Open Kodi's own prompts for the optional add-ons selected in Skin settings."""
import sys

import xbmc

COMPANION = 'script.bingie.companion'
MANAGER = 'service.kodi.addonadmin'
CHOICES = {'companion': (COMPANION,), 'manager': (MANAGER,), 'both': (COMPANION, MANAGER)}


def setup(choice):
    for addon in CHOICES.get(choice, ()):
        enabled = f'System.AddonIsEnabled({addon})'
        if xbmc.getCondVisibility(enabled):
            if choice != 'both':
                xbmc.executebuiltin(f'Addon.OpenSettings({addon})')
            continue
        installed = xbmc.getCondVisibility(f'System.HasAddon({addon})')
        action = 'EnableAddon' if installed else 'InstallAddon'
        xbmc.executebuiltin(f'{action}({addon})', True)
        # Stop the pair if the user declined or the first install failed.
        if not xbmc.getCondVisibility(enabled):
            break


if __name__ == '__main__' and len(sys.argv) == 2:
    setup(sys.argv[1])
