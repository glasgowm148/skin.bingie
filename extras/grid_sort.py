"""Navigate an add-on's pages. Kodi loads, sorts and opens the original ListItems."""
import json
import sys
from urllib.parse import urlsplit

import xbmc
import xbmcgui

VIDEOS, GRID = 10025, 11172
# Same order as the entries in Custom_1173_PageSort.xml.
CHOICES = [('none', 'ascending'), ('title', 'ascending'), ('title', 'descending'),
           ('year', 'descending'), ('year', 'ascending'),
           ('rating', 'descending'), ('rating', 'ascending')]


def full_list_url(source, method, order):
    # Only providers that explicitly support the contract receive a new query.
    # Preserve filters, repeated keys and percent-encoding byte for byte.
    url = urlsplit(source)
    fields = [p for p in url.query.split('&') if p and p.partition('=')[0]
              not in ('page', 'new_page', 'bingie_sort', 'bingie_cursor')]
    direction = 'desc' if order == 'descending' else 'asc'
    fields.append(f'bingie_sort={method}.{direction}')
    return url._replace(query='&'.join(fields)).geturl()


def sort_grid(window, current, index):
    if not 0 <= index < len(CHOICES):
        return
    if current == VIDEOS:
        path = xbmc.getInfoLabel('Container.FolderPath')
        if index == 0 or not path.startswith('plugin://'):
            return
        window.clearProperty('GridHistory')
        scope = xbmc.getInfoLabel('Container.Property(Bingie.Sort)')
        window.setProperty('GridScope', scope if scope in ('all', 'rating') else 'page')
        window.setProperty('GridSource', path)
        window.setProperty('GridPath', path)
        window.setProperty('GridHeading', xbmc.getInfoLabel('Container.PluginCategory')
                           or xbmc.getInfoLabel('Container.FolderName'))
    elif window.getProperty('GridIndex') == str(index):
        return
    method, order = CHOICES[index]
    scope = window.getProperty('GridScope')
    if scope == 'all' or (scope == 'rating' and method in ('rating', 'none')):
        # A new global ranking has different page boundaries. Start at its
        # first item and leave it in provider order, including across Back.
        source = window.getProperty('GridSource')
        target = source if not index else full_list_url(source, method, order)
        window.clearProperty('GridHistory')
        window.setProperty('GridPath', target)
        method, order = CHOICES[0]
    window.setProperty('GridLabel', xbmc.getLocalizedString(31588 + index))
    window.setProperty('GridIndex', str(index))
    window.setProperty('GridSort', method)
    window.setProperty('GridOrder', order)
    window.setProperty('GridReset', 'true')
    if current == VIDEOS:
        xbmc.executebuiltin('ReplaceWindow(1172)')


def turn_page(window, action):
    pages = json.loads(window.getProperty('GridHistory') or '[]')
    if action == 'next':
        path = window.getProperty('GridPath')
        target = xbmc.getInfoLabel('Container(526).ListItem.FolderPath')
        if (not target.startswith('plugin://') or urlsplit(target).netloc != urlsplit(path).netloc
                or target == path):
            return
        pages.append(path)
    elif action == 'back' and pages:
        target = pages.pop()
    else:
        return
    window.setProperty('GridHistory', json.dumps(pages) if pages else '')
    window.setProperty('GridPath', target)
    window.setProperty('GridReset', 'true')


def main(args):
    current = xbmcgui.getCurrentWindowId()
    if current not in (VIDEOS, GRID):
        return
    window = xbmcgui.Window(GRID)
    if len(args) == 2 and args[0] == 'sort' and args[1].isdigit():
        sort_grid(window, current, int(args[1]) - 1)
    elif current == GRID and len(args) == 1:
        turn_page(window, args[0])


if __name__ == '__main__':
    main(sys.argv[1:])
