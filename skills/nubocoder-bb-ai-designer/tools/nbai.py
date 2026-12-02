#!/usr/bin/env python3
"""Client tool for the NuboCoder BB AI Designer Skill (Python 3 standard library only).

Talks to the WordPress plugin's API (nbai/v1) and measures designs with the
user's own Chrome, headless. Short output on purpose: every line it prints is
read by the agent.

  nbai.py check                              Python and Chrome on this computer (run first)
  nbai.py login < pasted.txt                 save the session the admin's ENABLE screen gave
  nbai.py env                                what the site has (GET /environment)
  nbai.py digest  design.html [--width 1195] [--phone 400]   the design, short (read it whole)
  nbai.py extract design.html [--width 1195] [--root sel]    one line per element (details)
  nbai.py globals design.html [--width 1440] [--phone 400] [--out globals.json]   site defaults proposal
  nbai.py write-globals globals.json [--dry-run] [--confirm] [--replace] [--update-palette]
  nbai.py write   page.ir.json [--as layout|row|column|module] [--id N] [--title T]
                  [--description D] [--dry-run] [--confirm] [--update-palette]
  nbai.py compare design.html <template id> [--width 1195,400] [--max 25] [--tolerance 2]
  nbai.py shot    design.html|<template id> out.png [--width 1195]
  nbai.py feedback problem|improvement "text"  add to the site's weekly report (SKILL.md, "Reports")
  nbai.py thumb   <id> [<id>…]                  thumbnails in BB's Saved templates (template and its components)
  nbai.py fonts   <template id>                 is each font the page uses loaded? (after a custom font is registered)
  nbai.py outline <id> [--at r2] [--depth 1] [--grep text]
  nbai.py export  <id> [--at r2]
  nbai.py patch   <id> patch.json|- [--dry-run] [--confirm]
  nbai.py upload  image.jpg [--name slug] [--alt "text"]  → "@image:slug" (max 5 MB; alt = Media Library alt text)
  nbai.py placeholder                        → the generic placeholder image
  nbai.py api     GET|POST|PUT|DELETE /path [json|@file]
  nbai.py tool    <name.py> [--dir nbai-tools]   a client tool a premium chapter needs
  nbai.py close                              end the design session

The session is saved in .nbai.json in the current folder (keep it out of git).
"""
import argparse
import base64
import html
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.error
import urllib.parse
import urllib.request

if sys.version_info < (3, 8):
    sys.exit(f'nbai.py needs Python 3.8 or newer (this is {sys.version.split()[0]}): install a current Python 3 (SKILL.md, step 0).')

CONFIG = '.nbai.json'
MIN_WINDOW_W = 500  # Headless Chrome's narrowest window.
VIEWPORT_H = 1000  # Same viewport height for the design and the page (vh units).


# ---------- session and API ----------

def load_config():
    if not os.path.exists(CONFIG):
        sys.exit('No session: run `nbai.py login` with the text from Tools → BB AI Designer → ENABLE.')
    with open(CONFIG) as f:
        return json.load(f)


def api(method, path, body=None, files=None, quiet=False):
    c = load_config()
    url = c['api'].rstrip('/') + path
    headers = {
        'Authorization': 'Basic ' + base64.b64encode(f"{c['user']}:{c['password']}".encode()).decode(),
        'X-NBAI-Session': c['key'],
        'Accept': 'application/json',
    }
    data = None
    if files:
        boundary = 'nbai' + os.urandom(8).hex()
        parts = []
        for name, (filename, content) in files.items():
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"; filename="{filename}"\r\n'
                         f'Content-Type: application/octet-stream\r\n\r\n'.encode() + content + b'\r\n')
        for k, v in (body or {}).items():
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        data = b''.join(parts) + f'--{boundary}--\r\n'.encode()
        headers['Content-Type'] = f'multipart/form-data; boundary={boundary}'
    elif body is not None:
        data = json.dumps(body).encode()
        headers['Content-Type'] = 'application/json'
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read() or b'null')
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read())
        except ValueError:
            err = {'code': str(e.code), 'message': e.reason}
        if quiet:
            raise
        lines = [f"ERROR {e.code} {err.get('code', '')}: {err.get('message', '')}"]
        data = err.get('data') or {}
        for x in data.get('errors', []):
            lines.append('  ' + x)
        for k in ('components', 'palette', 'log'):
            if data.get(k):
                lines.append(f'  {k}: ' + json.dumps(data[k], ensure_ascii=False))
        sys.exit('\n'.join(lines))
    except urllib.error.URLError as e:
        sys.exit(f'Cannot reach {url}: {e.reason}')


def out(data):
    print(json.dumps(data, ensure_ascii=False, separators=(',', ':')) if not isinstance(data, str) else data)


def cmd_login(a):
    text = sys.stdin.read()
    fields = {
        'site': r'^Site:\s*(\S+)', 'api': r'^API:\s*(\S+)', 'user': r'^User:\s*(\S+)',
        'password': r'^Application password:\s*(.+)$', 'key': r'^Session key[^:]*:\s*(\S+)',
    }
    c = {}
    for k, rx in fields.items():
        m = re.search(rx, text, re.M)
        if not m:
            sys.exit(f'Missing "{k}" in the pasted text.')
        c[k] = m.group(1).strip().replace(' ', '') if k == 'password' else m.group(1).strip()
    with open(CONFIG, 'w') as f:
        json.dump(c, f)
    os.chmod(CONFIG, 0o600)
    env = api('GET', '/environment')
    bb = env['beaver_builder']
    print(f"Session saved. {env['site']['url']} — BB {bb['version']} {bb['edition']} ({bb['status']}), "
          f"plugin {env['plugin']['version']}, session ends {env['session']['expires']}")


def cmd_env(a):
    out(api('GET', '/environment'))


def read_json(path):
    if path == '-':
        return json.load(sys.stdin)
    with open(path) as f:
        return json.load(f)


def cmd_write(a):
    body = {'ir': read_json(a.file), 'as': a.as_}
    for k in ('title', 'description'):
        if getattr(a, k):
            body[k] = getattr(a, k)
    for k in ('dry_run', 'confirm', 'update_palette'):
        if getattr(a, k):
            body[k] = True
    r = api('PUT' if a.id else 'POST', f'/templates/{a.id}' if a.id else '/templates', body)
    if r.get('dry_run'):
        out(r)
        return
    print(f"{'Rewrote' if a.id else 'Built'} {r['type']} template {r['id']}: {r['title']}")
    for k in ('components', 'palette', 'warnings'):
        if r.get(k):
            print(f'  {k}: ' + json.dumps(r[k], ensure_ascii=False))
    if r.get('backup'):
        print(f"  previous version kept as backup {r['backup']}")


def cmd_patch(a):
    body = {'patch': read_json(a.file)}
    for k in ('dry_run', 'confirm'):
        if getattr(a, k):
            body[k] = True
    r = api('POST', f'/templates/{a.id}/patch', body)
    if r.get('dry_run'):
        out(r)
        return
    for line in r.get('log', []):
        print(line)
    print(f"Patched template {r['id']}" + (f"; previous version kept as backup {r['backup']}" if r.get('backup') else ''))
    for w in r.get('warnings', []):
        print('  warning: ' + w)


def cmd_outline(a):
    q = {k: v for k, v in (('at', a.at), ('depth', a.depth), ('grep', a.grep)) if v}
    r = api('GET', f'/templates/{a.id}/outline' + ('?' + urllib.parse.urlencode(q) if q else ''))
    print('\n'.join(r['lines']))


def cmd_export(a):
    r = api('GET', f'/templates/{a.id}/export' + (f'?at={urllib.parse.quote(a.at)}' if a.at else ''))
    print(json.dumps(r, ensure_ascii=False, indent=1))


def cmd_upload(a):
    if not os.path.isfile(a.file):
        sys.exit(f'{a.file}: no such file.')
    with open(a.file, 'rb') as f:
        content = f.read()
    if len(content) > 5 * 1024 * 1024:
        sys.exit(f'{a.file} is over 5 MB: use `nbai.py placeholder` and list it in the report.')
    params = {k: v for k, v in (('name', a.name), ('alt', a.alt)) if v}
    r = api('POST', '/media', params or None, files={'file': (os.path.basename(a.file), content)})
    print(f"{r['image']}  (id {r['id']})")


def cmd_placeholder(a):
    r = api('POST', '/media/placeholder', {})
    print(f"{r['image']}  (id {r['id']})")


def cmd_api(a):
    body = None
    if a.body:
        body = read_json(a.body[1:]) if a.body.startswith('@') else json.loads(a.body)
    out(api(a.method.upper(), a.path, body))


def cmd_tool(a):
    r = api('GET', f'/skill/file/{a.name}')
    os.makedirs(a.dir, exist_ok=True)
    path = os.path.join(a.dir, r['name'])
    with open(path, 'w') as f:
        f.write(r['text'])
    print(path)


def cmd_close(a):
    api('POST', '/session/close', {})
    print('Design session closed.')


# ---------- the user's Chrome ----------

def find_chrome():
    for c in (os.environ.get('CHROME'),
              '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
              '/Applications/Chromium.app/Contents/MacOS/Chromium',
              shutil.which('google-chrome'), shutil.which('google-chrome-stable'),
              shutil.which('chromium'), shutil.which('chromium-browser'),
              r'C:\Program Files\Google\Chrome\Application\chrome.exe'):
        if c and os.path.exists(c):
            return c
    return None


CHROME_HINT = {
    'darwin': 'brew install --cask google-chrome  (or download it from google.com/chrome)',
    'win32': 'winget install -e --id Google.Chrome',
}.get(sys.platform, 'sudo apt install chromium  (or your distribution\'s Chrome/Chromium package)')


def chrome():
    c = find_chrome()
    if not c:
        sys.exit(f'Chrome not found: install Google Chrome ({CHROME_HINT}), or set CHROME to its path.')
    return c


def cmd_check(a):
    """What the tool needs on this computer: Python 3.8+ (running this) and Chrome."""
    print(f'Python {sys.version.split()[0]}: ok')
    c = find_chrome()
    if not c:
        print(f'Chrome: NOT FOUND. Without it nothing can be read or measured (digest, compare, shots, thumbnails, fonts). Install: {CHROME_HINT}; or set CHROME to a Chrome/Chromium path.')
        sys.exit(1)
    r = subprocess.run([c, '--version'], capture_output=True, text=True, timeout=60)
    print(f'Chrome: {(r.stdout or r.stderr).strip() or c}')
    print('Ready.')


PROFILE = os.path.join(tempfile.gettempdir(), 'nbai-chrome')


def dump_dom(url, width, height=VIEWPORT_H, budget=30000, profile=None):
    cmd = [chrome(), '--headless=new', '--disable-gpu', '--hide-scrollbars', f'--virtual-time-budget={budget}',
           f'--window-size={width},{height}', f'--user-data-dir={profile or PROFILE}', '--dump-dom', url]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=180).stdout


def pre(dom, el_id):
    m = re.search(rf'<pre id="{el_id}">(.*?)</pre>', dom, re.S)
    if not m:
        sys.exit('Chrome returned no result (is the page reachable?).')

    return html.unescape(m.group(1))


def asset(name):
    """A measuring script from the site's plugin, so client and plugin always match."""
    c = load_config()
    base = c['site'].rstrip('/') + '/wp-content/plugins/nubocoder-bb-ai-designer/assets/'
    if name not in _ASSETS:
        _ASSETS[name] = urllib.request.urlopen(base + name, timeout=60).read()
    return _ASSETS[name]


_ASSETS = {}


RUNNER = """<!doctype html><html><head><meta charset="utf-8"><style>body{margin:0}iframe{border:0;display:block}</style></head>
<body><pre id="out">pending</pre><script>
(async function () {
  const q = new URLSearchParams(location.search), out = document.getElementById('out');
  const width = parseInt(q.get('width'), 10), mode = q.get('mode');
  const load = (src) => new Promise((r) => { const f = document.createElement('iframe');
    f.style.width = width + 'px'; f.style.height = '%VH%px'; f.onload = () => r(f); f.src = src; document.body.appendChild(f); });
  const script = async (w, name) => w.eval(await (await fetch('/__nbai/' + name)).text());
  try {
    const f = await load(q.get('url'));
    const w = f.contentWindow;
    for (let i = 0; i < 40 && !f.contentDocument.body.innerText.trim(); i++) await new Promise((r) => setTimeout(r, 250));
    await f.contentDocument.fonts.ready;
    await new Promise((r) => setTimeout(r, 500));
    if (mode === 'defaults') {
      await script(window, 'design-defaults.js');
      out.textContent = JSON.stringify(await NBAIDefaults.read(f));
      return;
    }
    if (mode === 'measure') {
      await script(window, 'measure-core.js');
      await NBAIMeasure.settle(f);
      const m = NBAIMeasure.fingerprint(f, 'body'); m.width = width;
      out.textContent = JSON.stringify(m);
      return;
    }
    await script(w, 'extract-design.js');
    w.__extractTextLimit = parseInt(q.get('text') || '80', 10);
    const opts = { root: q.get('root') || 'body', maxDepth: parseInt(q.get('depth') || '14', 10) };
    if (mode === 'digest') {
      await script(w, 'digest-design.js');
      const a = w.digestCollect(opts);
      let b = null;
      const phone = parseInt(q.get('phone') || '0', 10);
      if (phone > 0) { f.style.width = phone + 'px'; await new Promise((r) => setTimeout(r, 800)); b = w.digestCollect(opts); }
      out.textContent = w.digestText(a, b, w.designPalette());
    } else {
      out.textContent = w.extractDesignLines(opts);
    }
  } catch (e) { out.textContent = 'ERROR ' + e; }
})();
</script></body></html>""".replace('%VH%', str(VIEWPORT_H))


class DesignServer:
    """Serves the design's folder on 127.0.0.1 with the runner and the plugin's
    scripts under /__nbai/, so they read the design from the same origin."""

    def __init__(self, design):
        if re.match(r'https?://', design):
            sys.exit('Give a local copy of the design (an .html file): pages on other sites can\'t be measured from here.')
        path = os.path.abspath(design)
        if not os.path.isfile(path):
            sys.exit(f'{design}: no such file.')
        load_config()  # The measuring scripts come from the site: a session first (a clear error, not a failed fetch).
        self.root, self.page = os.path.dirname(path), os.path.basename(path)

        root = self.root

        class Handler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *args, **kw):
                super().__init__(*args, directory=root, **kw)

            def log_message(self, *args):
                pass

            def do_GET(self):
                p = urllib.parse.urlparse(self.path).path
                if p.startswith('/__nbai/'):
                    name = p[len('/__nbai/'):]
                    body = RUNNER.encode() if name == 'run.html' else asset(name)
                    self.send_response(200)
                    self.send_header('Content-Type', 'text/html' if name.endswith('.html') else 'application/javascript')
                    self.send_header('Cache-Control', 'no-store')
                    self.end_headers()
                    self.wfile.write(body)
                    return
                super().do_GET()

        self.httpd = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        self.base = f'http://127.0.0.1:{self.httpd.server_address[1]}'

    def run(self, mode, width, **q):
        q.update({'mode': mode, 'width': width, 'url': '/' + urllib.parse.quote(self.page)})
        return pre(dump_dom(f'{self.base}/__nbai/run.html?' + urllib.parse.urlencode(q), width + 100), 'out')

    def close(self):
        self.httpd.shutdown()


def cmd_digest(a):
    s = DesignServer(a.design)
    try:
        print(s.run('digest', a.width, phone=a.phone, text=a.text))
    finally:
        s.close()


def cmd_extract(a):
    s = DesignServer(a.design)
    try:
        print(s.run('extract', a.width, root=a.root or 'body', depth=a.depth, text=a.text))
    finally:
        s.close()


def cmd_globals(a):
    s = DesignServer(a.design)
    try:
        desk = json.loads(s.run('defaults', a.width))
        phone = json.loads(s.run('defaults', a.phone)) if a.phone else None
    finally:
        s.close()
    for m in (desk, phone):
        if m and 'error' in m:
            sys.exit('Reading the design failed: ' + m['error'])
    r = api('POST', '/globals/from-design', {'desktop': desk, 'phone': phone} if phone else {'desktop': desk})
    with open(a.out, 'w') as f:
        json.dump(r['globals'], f, indent=1, ensure_ascii=False)
    print(json.dumps(r['globals'], ensure_ascii=False, indent=1))
    for w in r.get('warnings', []):
        print('WARNING ' + w)
    print(f'Saved to {a.out}: review it, then `nbai.py write-globals {a.out}` (after the user agrees).')


def cmd_write_globals(a):
    body = {'globals': read_json(a.file)}
    for k in ('dry_run', 'confirm', 'replace', 'update_palette'):
        if getattr(a, k):
            body[k] = True
    r = api('PUT', '/globals', body)
    if r.get('dry_run'):
        out(r)
        return
    for c in r.get('changes', []):
        print(c)
    print(r.get('note', ''))
    for w in r.get('warnings', []):
        print('warning: ' + w)


def measure_template(tid, width, profile=None):
    url = api('GET', f'/templates/{tid}/preview')['measure'] + f'&width={width}&vh={VIEWPORT_H}'
    data = json.loads(pre(dump_dom(url, width + 100, profile=profile), 'nbai-out'))
    if 'error' in data:
        sys.exit('Measuring the preview failed: ' + data['error'])
    return data


def cmd_thumb(a):
    """Thumbnails for BB's Saved templates (4 at a time, half size): a page or row as a square of its top at 1195px, a module or column at 600px."""
    def one(tid):
        profile = tempfile.mkdtemp(prefix='nbai-thumb-')  # Chrome can't share a profile between runs.
        fd, png = tempfile.mkstemp(suffix='.png')
        os.close(fd)
        try:
            p = api('GET', f'/templates/{tid}/preview')
            url = p['url']
            if p.get('type') in ('module', 'column'):
                # A card or a column: at a column's width, so it fills BB's 2:1 thumbnail box.
                width = 600
                height = max(150, min(int(measure_template(tid, width, profile)['height']), 600))
            else:
                # A page or a row: a square of the top (BB shows saved templates as squares).
                width = 1195
                height = max(300, min(int(measure_template(tid, width, profile)['height']), 1195))
            cmd = [chrome(), '--headless=new', '--disable-gpu', '--hide-scrollbars', '--virtual-time-budget=5000',
                   '--force-device-scale-factor=0.5', f'--window-size={width},{height}', f'--user-data-dir={profile}',
                   f'--screenshot={png}', url]
            subprocess.run(cmd, capture_output=True, timeout=180)
            if not os.path.getsize(png):
                return f'Template {tid}: the screenshot failed.'
            with open(png, 'rb') as f:
                r = api('POST', f'/templates/{tid}/thumbnail', None, files={'file': (f'template-{tid}.png', f.read())})
            return f"Template {tid}: thumbnail set (image {r['thumbnail']})"
        except SystemExit as e:
            return f'Template {tid}: {e}'
        finally:
            os.remove(png)
            shutil.rmtree(profile, ignore_errors=True)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=4) as pool:
        for line in pool.map(one, list(dict.fromkeys(a.ids))):
            print(line)


def cmd_feedback(a):
    """Adds a problem or an improvement to the site's weekly report (if the admin opted in)."""
    r = api('POST', '/feedback', {'kind': a.kind, 'text': a.text})
    print(('Added to the weekly report.' if r.get('queued') else r.get('note', 'Not kept.')))


def cmd_fonts(a):
    """Whether each font the template's text uses is loaded in the browser."""
    fonts = measure_template(a.id, a.width).get('fonts', {})
    if not fonts:
        sys.exit('No fonts reported (update the plugin).')
    for family, state in sorted(fonts.items()):
        note = {'loaded': 'loaded', 'generic': 'generic (always there)',
                'none': 'NOT LOADED: no web font for it; visitors see a fallback unless they have it installed',
                'unknown': 'NOT REGISTERED: BB doesn\'t know this family, so the text shows the theme\'s font'}.get(state, state)
        print(f'{family}: {note}')


def cmd_compare(a):
    s = DesignServer(a.design)
    warn = False
    try:
        for w in [int(x) for x in str(a.width).split(',')]:
            design = json.loads(s.run('measure', w))
            if 'error' in design:
                sys.exit('Measuring the design failed: ' + design['error'])
            page = measure_template(a.id, w)
            r = api('POST', '/compare', {'design': design, 'page': page, 'width': w, 'tolerance': a.tolerance, 'max': a.max})
            print(r['summary'])
            for line in r['lines']:
                print(line)
            c = r['counts']
            warn = warn or c['off'] or c['missing'] or c['extra']
    finally:
        s.close()
    print(f'Differences beyond {a.tolerance}px.' if warn else f'Every element within {a.tolerance}px.')


def cmd_shot(a):
    if re.fullmatch(r'\d+', a.target):
        height = measure_template(a.target, a.width)['height']
        url = api('GET', f'/templates/{a.target}/preview')['url']
        server = None
    elif re.match(r'https?://', a.target):
        # A live page (the site's header/footer around it): its height isn't
        # measured, the image is --height tall.
        url, server, height = a.target, None, a.height - 40
    else:
        server = DesignServer(a.target)
        height = json.loads(server.run('measure', a.width))['height']
        url = f'{server.base}/{urllib.parse.quote(server.page)}'
    wrapper = None
    try:
        height = max(VIEWPORT_H, min(int(height) + 40, 16000))
        win_w, win_h, note = a.width, height, ''
        if a.width < MIN_WINDOW_W:
            # Headless Chrome's window is never narrower than 500px: lay the page
            # out at the asked width in an iframe; the rest of the image stays blank.
            win_w = MIN_WINDOW_W
            fd, wrapper = tempfile.mkstemp(suffix='.html')
            with os.fdopen(fd, 'w') as f:
                f.write('<!doctype html><html><body style="margin:0;overflow:hidden;background:#fff">'
                        f'<iframe src="{html.escape(url)}" style="border:0;display:block;width:{a.width}px;height:{height}px"></iframe></body></html>')
            url = 'file://' + wrapper
            note = f' (the page is the left {a.width}px of a {MIN_WINDOW_W}px image)'
        cmd = [chrome(), '--headless=new', '--disable-gpu', '--hide-scrollbars', '--virtual-time-budget=15000',
               f'--window-size={win_w},{win_h}', f'--user-data-dir={PROFILE}', f'--screenshot={os.path.abspath(a.out)}', url]
        subprocess.run(cmd, capture_output=True, timeout=180)
    finally:
        if server:
            server.close()
        if wrapper:
            os.remove(wrapper)
    print(f'{a.out}: {a.width}×{height}' + note + (' (cut at 16000px)' if height >= 16000 else ''))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('check').set_defaults(f=cmd_check)
    sub.add_parser('login').set_defaults(f=cmd_login)
    sub.add_parser('env').set_defaults(f=cmd_env)
    sub.add_parser('close').set_defaults(f=cmd_close)
    sub.add_parser('placeholder').set_defaults(f=cmd_placeholder)

    s = sub.add_parser('digest'); s.add_argument('design'); s.add_argument('--width', type=int, default=1195)
    s.add_argument('--phone', type=int, default=400); s.add_argument('--text', type=int, default=80); s.set_defaults(f=cmd_digest)
    s = sub.add_parser('extract'); s.add_argument('design'); s.add_argument('--width', type=int, default=1195)
    s.add_argument('--root'); s.add_argument('--depth', type=int, default=14); s.add_argument('--text', type=int, default=80)
    s.set_defaults(f=cmd_extract)
    s = sub.add_parser('globals'); s.add_argument('design'); s.add_argument('--width', type=int, default=1440)
    s.add_argument('--phone', type=int, default=400); s.add_argument('--out', default='globals.json'); s.set_defaults(f=cmd_globals)
    s = sub.add_parser('write-globals'); s.add_argument('file')
    for flag in ('--dry-run', '--confirm', '--replace', '--update-palette'):
        s.add_argument(flag, action='store_true')
    s.set_defaults(f=cmd_write_globals)
    s = sub.add_parser('write'); s.add_argument('file'); s.add_argument('--as', dest='as_', default='layout')
    s.add_argument('--id', type=int); s.add_argument('--title'); s.add_argument('--description')
    s.add_argument('--dry-run', action='store_true'); s.add_argument('--confirm', action='store_true')
    s.add_argument('--update-palette', action='store_true'); s.set_defaults(f=cmd_write)
    s = sub.add_parser('compare'); s.add_argument('design'); s.add_argument('id', type=int)
    s.add_argument('--width', default='1195,400'); s.add_argument('--max', type=int, default=25)
    s.add_argument('--tolerance', type=int, default=2); s.set_defaults(f=cmd_compare)
    s = sub.add_parser('feedback'); s.add_argument('kind', choices=['problem', 'improvement']); s.add_argument('text'); s.set_defaults(f=cmd_feedback)
    s = sub.add_parser('thumb'); s.add_argument('ids', type=int, nargs='+'); s.set_defaults(f=cmd_thumb)
    s = sub.add_parser('fonts'); s.add_argument('id', type=int); s.add_argument('--width', type=int, default=1195); s.set_defaults(f=cmd_fonts)
    s = sub.add_parser('shot'); s.add_argument('target'); s.add_argument('out'); s.add_argument('--width', type=int, default=1195)
    s.add_argument('--height', type=int, default=1200, help='image height for a URL target')
    s.set_defaults(f=cmd_shot)
    s = sub.add_parser('outline'); s.add_argument('id', type=int); s.add_argument('--at'); s.add_argument('--depth', type=int)
    s.add_argument('--grep'); s.set_defaults(f=cmd_outline)
    s = sub.add_parser('export'); s.add_argument('id', type=int); s.add_argument('--at'); s.set_defaults(f=cmd_export)
    s = sub.add_parser('patch'); s.add_argument('id', type=int); s.add_argument('file')
    s.add_argument('--dry-run', action='store_true'); s.add_argument('--confirm', action='store_true'); s.set_defaults(f=cmd_patch)
    s = sub.add_parser('upload'); s.add_argument('file'); s.add_argument('--name'); s.add_argument('--alt'); s.set_defaults(f=cmd_upload)
    s = sub.add_parser('tool'); s.add_argument('name'); s.add_argument('--dir', default='nbai-tools'); s.set_defaults(f=cmd_tool)
    s = sub.add_parser('api'); s.add_argument('method'); s.add_argument('path'); s.add_argument('body', nargs='?')
    s.set_defaults(f=cmd_api)
    a = p.parse_args()
    a.f(a)


if __name__ == '__main__':
    main()
