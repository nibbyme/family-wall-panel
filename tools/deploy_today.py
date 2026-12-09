#!/usr/bin/env python3
"""
Deploy dashboards/family-today-card.yaml to a Home Assistant dashboard and verify it.

Standard library only (no pip installs needed). Run from anywhere:
    python3 tools/deploy_today.py                 # deploy to dev-dashboard, view "today"
    python3 tools/deploy_today.py --dry-run       # only render the card and save debug files
    python3 tools/deploy_today.py --dashboard X   # another dashboard (url_path)
    python3 tools/deploy_today.py --card dashboards/family-row-card.yaml --view row --title Uge
    python3 tools/deploy_today.py --card dashboards/family-stack-card.yaml --view wall --title Væg --wall-from wall \
        --base-file dashboards/overview-production-wall-view.json --max-columns 3 --theme family-wall
        (DEV wall: only section 1 is replaced; sections 2+ come from the production export when that file changed,
         otherwise they are left as the user arranged them)
    python3 tools/deploy_today.py --card dashboards/family-stack-card.yaml --view wall --title Væg --wall-from wall --max-columns 3 --dashboard lovelace
        (production: ONLY when the user says so. Replaces only section 1 of the Overview 'wall' view, sets 3 columns)
        (copies view 'tomorrow' to 'wall' and puts the card as the only card of its FIRST section;
         the other sections stay exactly as in 'tomorrow'. 'tomorrow' itself is not changed.)

Connection (first that works):
  * SUPERVISOR_TOKEN set (add-on with API access): http://supervisor/core.
  * Token from HA_TOKEN or the file ~/.ha_token (a long-lived access token); URL from HA_URL, else it tries
    http://homeassistant:8123, http://homeassistant.local:8123, http://localhost:8123, http://192.168.1.195:8123.

What it does:
  1. Reads the card file and its VERSION tag.
  2. Renders the card's template through /api/template and writes debug/card_today.md and debug/card_today.svg.
  3. Loads the dashboard config over the websocket API, backs it up outside the repo,
     creates or replaces the view with path "today" (type panel, exactly one card: this one),
     saves it, reads it back and checks the saved card is byte-identical to the repo file.
Prints OK on success. Exit code 0 = deployed and verified, anything else = failed (message says why).
"""
import argparse, base64, json, os, re, socket, ssl, struct, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
CARD = os.path.join(REPO, 'dashboards', 'family-today-card.yaml')
DEBUG = os.path.join(REPO, 'debug')
VIEW = {'title': 'I dag', 'path': 'today', 'type': 'panel', 'icon': 'mdi:calendar-today'}


def fail(msg, code=1):
    print('FAILED: ' + msg)
    sys.exit(code)


# ---------------------------------------------------------------- card file
def read_card(path):
    """Return the markdown content of the card (the YAML literal block after 'content: |')."""
    lines = open(path, encoding='utf-8').read().split('\n')
    try:
        start = next(i for i, l in enumerate(lines) if l.rstrip() == 'content: |')
    except StopIteration:
        fail('no "content: |" line in ' + path)
    out = []
    for l in lines[start + 1:]:
        if l.strip() == '':
            out.append('')
        elif l.startswith('  '):
            out.append(l[2:])
        else:
            break
    while out and out[-1] == '':
        out.pop()
    return '\n'.join(out) + '\n'


# ---------------------------------------------------------------- connection
def _probe(url, tok):
    try:
        req = urllib.request.Request(url.rstrip('/') + '/api/', headers={'Authorization': 'Bearer ' + tok})
        with urllib.request.urlopen(req, timeout=4) as r:
            return r.status == 200
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            fail('Home Assistant at %s rejected the token (HTTP %s). Make a new long-lived access token.' % (url, e.code), 2)
        return False
    except Exception:
        return False


def conn():
    """Find credentials: SUPERVISOR_TOKEN (add-on), else HA_TOKEN env or a token file; URL from HA_URL or probing."""
    tok = os.environ.get('SUPERVISOR_TOKEN')
    if tok:
        return 'http://supervisor/core', tok
    tok = os.environ.get('HA_TOKEN')
    if not tok:
        for p in ('~/.ha_token', '~/.config/family-wall/ha_token'):
            p = os.path.expanduser(p)
            if os.path.isfile(p):
                tok = open(p).read().strip()
                break
    if not tok:
        fail('no Home Assistant token. Create a long-lived access token (HA profile > Security) and save it in ~/.ha_token '
             '(chmod 600), or set HA_TOKEN', 2)
    urls = [os.environ['HA_URL']] if os.environ.get('HA_URL') else []
    urls += [u for u in os.environ.get('FAMILY_WALL_URLS', '').split(',') if u]
    urls += ['http://homeassistant:8123', 'http://homeassistant.local:8123', 'http://localhost:8123',
             'http://192.168.1.195:8123']
    for u in urls:
        if _probe(u, tok):
            print('connected to ' + u)
            return u.rstrip('/'), tok
    fail('token found, but no Home Assistant answered on: ' + ', '.join(urls) + ' (set HA_URL)', 2)


def rest(base, tok, path, payload):
    req = urllib.request.Request(base + path, data=json.dumps(payload).encode(),
                                 headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read().decode('utf-8')
    except urllib.error.HTTPError as e:
        fail('%s returned HTTP %s: %s' % (path, e.code, e.read().decode('utf-8', 'replace')[:500]), 3)


class WS:
    """Minimal websocket client (RFC 6455), enough for the Home Assistant API."""

    def __init__(self, url):
        u = urllib.parse.urlparse(url)
        port = u.port or (443 if u.scheme == 'wss' else 80)
        s = socket.create_connection((u.hostname, port), timeout=60)
        if u.scheme == 'wss':
            s = ssl.create_default_context().wrap_socket(s, server_hostname=u.hostname)
        self.s, self.buf = s, b''
        key = base64.b64encode(os.urandom(16)).decode()
        host = u.hostname + ('' if u.port is None else ':%d' % u.port)
        self.s.sendall(('GET %s HTTP/1.1\r\nHost: %s\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n'
                        'Sec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n'
                        % (u.path or '/', host, key)).encode())
        while b'\r\n\r\n' not in self.buf:
            chunk = self.s.recv(4096)
            if not chunk:
                fail('websocket handshake: connection closed', 4)
            self.buf += chunk
        head, self.buf = self.buf.split(b'\r\n\r\n', 1)
        if b' 101' not in head.split(b'\r\n')[0]:
            fail('websocket handshake refused: ' + head.split(b'\r\n')[0].decode('latin1'), 4)

    def _read(self, n):
        while len(self.buf) < n:
            chunk = self.s.recv(65536)
            if not chunk:
                fail('websocket closed by server', 4)
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def _frame(self, opcode, data):
        mask = os.urandom(4)
        n = len(data)
        head = bytes([0x80 | opcode])
        if n < 126:
            head += bytes([0x80 | n])
        elif n < 65536:
            head += bytes([0x80 | 126]) + struct.pack('>H', n)
        else:
            head += bytes([0x80 | 127]) + struct.pack('>Q', n)
        self.s.sendall(head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def send(self, obj):
        self._frame(0x1, json.dumps(obj).encode('utf-8'))

    def recv(self):
        parts = []
        while True:
            b1, b2 = self._read(2)
            fin, op = b1 & 0x80, b1 & 0x0F
            n = b2 & 0x7F
            if n == 126:
                n = struct.unpack('>H', self._read(2))[0]
            elif n == 127:
                n = struct.unpack('>Q', self._read(8))[0]
            mask = self._read(4) if b2 & 0x80 else None
            data = self._read(n)
            if mask:
                data = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
            if op == 0x9:
                self._frame(0xA, data)
                continue
            if op == 0x8:
                fail('websocket closed by server', 4)
            if op in (0x0, 0x1, 0x2):
                parts.append(data)
                if fin:
                    return json.loads(b''.join(parts).decode('utf-8'))


class HA:
    def __init__(self, base, tok):
        self.ws = WS(base.replace('https://', 'wss://').replace('http://', 'ws://') + '/api/websocket'
                     if not base.endswith('/core') else 'ws://supervisor/core/websocket')
        m = self.ws.recv()
        if m.get('type') != 'auth_required':
            fail('unexpected first websocket message: %s' % m, 4)
        self.ws.send({'type': 'auth', 'access_token': tok})
        m = self.ws.recv()
        if m.get('type') != 'auth_ok':
            fail('websocket auth failed: %s' % m, 4)
        self.n = 0

    def call(self, **msg):
        self.n += 1
        msg['id'] = self.n
        self.ws.send(msg)
        while True:
            m = self.ws.recv()
            if m.get('id') == self.n and m.get('type') == 'result':
                if not m.get('success'):
                    fail('%s failed: %s' % (msg['type'], m.get('error')), 5)
                return m.get('result')


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dashboard', default='dev-dashboard')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--card', default=CARD)
    ap.add_argument('--view', default='today')
    ap.add_argument('--title', default='I dag')
    ap.add_argument('--wall-from', default=None)
    ap.add_argument('--max-columns', type=int, default=None)
    ap.add_argument('--theme', default=None)
    ap.add_argument('--base-file', default=None)
    ap.add_argument('--fix-aula', default=None)
    ap.add_argument('--fix-warnings', default=None)
    a = ap.parse_args()

    card = a.card if os.path.isabs(a.card) else os.path.join(REPO, a.card)
    content = read_card(card)
    VIEW.update({'path': a.view, 'title': a.title})
    tag = a.view
    m = re.search(r"VERSION = '([^']+)'", content)
    version = m.group(1) if m else 'unknown'
    print('card %s, %d chars' % (version, len(content)))

    base, tok = conn()

    # render proof
    out = rest(base, tok, '/api/template', {'template': content})
    os.makedirs(DEBUG, exist_ok=True)
    open(os.path.join(DEBUG, 'card_%s.md' % tag), 'w', encoding='utf-8').write(out)
    mm = re.search(r'base64,([A-Za-z0-9+/=]+)', out)
    if not mm:
        fail('rendered card has no SVG image. First 300 chars: ' + out[:300], 6)
    svg = base64.b64decode(mm.group(1)).decode('utf-8')
    open(os.path.join(DEBUG, 'card_%s.svg' % tag), 'w', encoding='utf-8').write(svg)
    if version not in svg:
        fail('rendered SVG does not contain the version tag %s' % version, 6)
    print('rendered OK, svg %d bytes -> debug/card_%s.svg' % (len(svg), tag))
    if a.dry_run:
        print('OK (dry run, nothing deployed)')
        return

    ha = HA(base, tok)
    cfg = ha.call(type='lovelace/config', url_path=a.dashboard, force=False)
    bdir = os.path.expanduser('~/.family_wall_backups')
    os.makedirs(bdir, exist_ok=True)
    bfile = os.path.join(bdir, '%s.%s.json' % (a.dashboard, time.strftime('%Y%m%d-%H%M%S')))
    json.dump(cfg, open(bfile, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('backup -> ' + bfile)

    views = cfg.setdefault('views', [])
    card_obj = {'type': 'markdown', 'content': content}
    synced = None
    if a.wall_from:
        srcv = next((v for v in views if v.get('path') == a.wall_from), None)
        # --base-file: a view exported from production. When that file changed since the last sync (or the
        # target view does not exist yet), the other sections are taken from it. Otherwise the target view is
        # updated in place, so manual edits in sections 2+ are kept.
        if a.base_file:
            bpath = a.base_file if os.path.isabs(a.base_file) else os.path.join(REPO, a.base_file)
            braw = open(bpath, 'rb').read()
            bsha = __import__('hashlib').sha256(braw).hexdigest()
            shafile = os.path.join(DEBUG, 'wall_base.sha')
            last = open(shafile).read().strip() if os.path.isfile(shafile) else ''
            if bsha != last or not srcv:
                srcv = json.loads(braw.decode('utf-8'))
                synced = (shafile, bsha)
                print('sections 2+ taken from %s (changed since last sync)' % a.base_file)
            else:
                print('base file unchanged since last sync: updating view "%s" in place' % a.wall_from)
        if not srcv or not srcv.get('sections'):
            fail('view "%s" not found or has no sections' % a.wall_from, 5)
        view = json.loads(json.dumps(srcv))
        view['path'], view['title'] = a.view, a.title
        view.pop('icon', None)
        view['sections'][0]['cards'] = [dict(card_obj, grid_options={'columns': 'full'}, card_mod={'style':
            'ha-card { background: none; box-shadow: none; border: none; }\n'
            'ha-markdown { padding: 0 !important; }'})]
        if a.max_columns:
            view['max_columns'] = a.max_columns
        if a.theme:
            view['theme'] = a.theme
        # --fix-aula FILE: replace the Aula section (Markdown cards cannot be tapped) with FILE: status + message per
        # child and Michael/Kristina read buttons. Only while the section lacks those buttons, so once applied it is
        # never overwritten again and later manual edits are kept.
        if a.fix_aula:
            fixed = json.load(open(a.fix_aula if os.path.isabs(a.fix_aula) else os.path.join(REPO, a.fix_aula), encoding='utf-8'))
            for i, sec in enumerate(view.get('sections', [])):
                txt = json.dumps(sec)
                # replace the Aula section until it has the Michael/Kristina read buttons; never after that
                if 'aula_summary' in txt and 'aula_mark_read' not in txt:
                    view['sections'][i] = fixed
                    print('Aula section %d replaced with read buttons (Michael/Kristina)' % (i + 1))
        # --fix-warnings CARD: replace the old per-warning conditional cards (skybrud/storm/snestorm) with ONE banner
        # card at the top of that section, shown only while sensor.family_warnings > 0. Once the banner is in the
        # view this does nothing, so later manual edits are kept.
        if a.fix_warnings and 'family_warnings' not in json.dumps(view):
            wpath = a.fix_warnings if os.path.isabs(a.fix_warnings) else os.path.join(REPO, a.fix_warnings)
            banner = {'type': 'markdown', 'content': read_card(wpath), 'grid_options': {'columns': 'full'},
                      'visibility': [{'condition': 'numeric_state', 'entity': 'sensor.family_warnings', 'above': 0}],
                      'card_mod': {'style': 'ha-card { background: none; box-shadow: none; border: none; }\n'
                                            'ha-markdown { padding: 0 !important; }'}}
            for i, sec in enumerate(view.get('sections', [])):
                old = [c for c in sec.get('cards', []) if c.get('type') == 'conditional' and
                       any(x in json.dumps(c) for x in ('skybrud_alert', 'storm_alert', 'snestorm_alert'))]
                if old:
                    sec['cards'] = [banner] + [c for c in sec['cards'] if c not in old]
                    print('section %d: %d warning cards replaced by the banner' % (i + 1, len(old)))
                    break
    else:
        view = dict(VIEW, cards=[card_obj])
    idx = next((i for i, v in enumerate(views) if v.get('path') == VIEW['path']), None)
    if idx is None:
        views.append(view)
        print('view "%s" created' % a.view)
    else:
        views[idx] = view
        print('view "%s" replaced' % a.view)
    ha.call(type='lovelace/config/save', url_path=a.dashboard, config=cfg)

    back = ha.call(type='lovelace/config', url_path=a.dashboard, force=True)
    v = next((v for v in back.get('views', []) if v.get('path') == VIEW['path']), None)
    if a.wall_from:
        ok = bool(v) and v.get('sections') and v['sections'][0].get('cards', [{}])[0].get('content') == content
        ok = ok and (not a.max_columns or v.get('max_columns') == a.max_columns)
        ok = ok and (not a.theme or v.get('theme') == a.theme)
    else:
        ok = bool(v) and v.get('type') == 'panel' and len(v.get('cards', [])) == 1 and v['cards'][0].get('content') == content
    if not ok:
        fail('verification: saved view does not match the repo card', 7)
    if synced:
        open(synced[0], 'w').write(synced[1] + '\n')
    print('OK: /%s/%s shows %s (verified)' % (a.dashboard, a.view, version))


if __name__ == '__main__':
    main()
