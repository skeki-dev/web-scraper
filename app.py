from flask import Flask, render_template_string, request, send_file, jsonify
import requests
from bs4 import BeautifulSoup
import json
import io
from urllib.parse import urljoin, urlparse
import time
import re
import os

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Web Scraper</title>
<link href="https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Unbounded:wght@300;600;900&display=swap" rel="stylesheet">
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
  :root {
    --bg: #0a0a0f; --surface: #111118; --border: #1e1e2e;
    --accent: #7c3aed; --accent2: #06b6d4; --text: #e2e8f0;
    --muted: #64748b; --success: #10b981; --error: #ef4444; --warn: #f59e0b;
  }
  body {
    background: var(--bg); color: var(--text);
    font-family: 'Space Mono', monospace;
    min-height: 100vh; display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    padding: 2rem; position: relative; overflow-x: hidden;
  }
  body::before {
    content: ''; position: fixed; top: -50%; left: -50%; width: 200%; height: 200%;
    background: radial-gradient(ellipse at 30% 20%, rgba(124,58,237,0.08) 0%, transparent 50%),
                radial-gradient(ellipse at 70% 80%, rgba(6,182,212,0.06) 0%, transparent 50%);
    pointer-events: none; z-index: 0;
  }
  .container { width: 100%; max-width: 720px; position: relative; z-index: 1; }
  .header { margin-bottom: 3rem; }
  .tag { font-size: 0.65rem; letter-spacing: 0.2em; color: var(--accent2); text-transform: uppercase; margin-bottom: 0.75rem; display: block; }
  h1 {
    font-family: 'Unbounded', sans-serif; font-weight: 900;
    font-size: clamp(2rem, 5vw, 3.2rem); line-height: 1; letter-spacing: -0.03em;
    background: linear-gradient(135deg, #fff 0%, #a78bfa 60%, #06b6d4 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; margin-bottom: 0.5rem;
  }
  .subtitle { color: var(--muted); font-size: 0.8rem; letter-spacing: 0.05em; }
  .card {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 16px; padding: 2rem; margin-bottom: 1rem; position: relative; overflow: hidden;
  }
  .card::before {
    content: ''; position: absolute; top: 0; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, var(--accent), transparent); opacity: 0.5;
  }
  label { display: block; font-size: 0.7rem; letter-spacing: 0.15em; text-transform: uppercase; color: var(--muted); margin-bottom: 0.5rem; }
  input[type="text"], input[type="number"] {
    width: 100%; background: var(--bg); border: 1px solid var(--border);
    border-radius: 8px; padding: 0.85rem 1rem; color: var(--text);
    font-family: 'Space Mono', monospace; font-size: 0.85rem;
    outline: none; transition: border-color 0.2s; margin-bottom: 1.5rem;
  }
  input:focus { border-color: var(--accent); }
  input::placeholder { color: var(--muted); }
  .mode-toggle { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.75rem; margin-bottom: 1.5rem; }
  .mode-option { position: relative; }
  .mode-option input[type="radio"] { position: absolute; opacity: 0; width: 0; height: 0; }
  .mode-option label {
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    padding: 1rem 0.75rem; background: var(--bg); border: 1px solid var(--border);
    border-radius: 10px; cursor: pointer; transition: all 0.2s;
    margin: 0; text-transform: none; letter-spacing: normal;
    font-size: 0.72rem; color: var(--muted); gap: 0.35rem; text-align: center; min-height: 110px;
  }
  .mode-option input:checked + label { border-color: var(--accent); background: rgba(124,58,237,0.1); color: var(--text); }
  .mode-icon { font-size: 1.4rem; }
  .mode-name { font-family: 'Unbounded', sans-serif; font-weight: 600; font-size: 0.65rem; }
  .mode-desc { font-size: 0.6rem; color: var(--muted); line-height: 1.4; }
  .info-banner { display: none; border-radius: 10px; padding: 0.85rem 1rem; margin-bottom: 1.5rem; font-size: 0.72rem; line-height: 1.7; }
  .info-banner.show { display: block; }
  .info-banner.warn { background: rgba(245,158,11,0.08); border: 1px solid rgba(245,158,11,0.25); color: var(--warn); }
  .info-banner.tip  { background: rgba(6,182,212,0.07); border: 1px solid rgba(6,182,212,0.2); color: var(--accent2); }
  .limit-presets { display: flex; gap: 0.5rem; flex-wrap: wrap; margin-top: -1rem; margin-bottom: 1.5rem; align-items: center; }
  .preset-btn { padding: 0.3rem 0.75rem; background: var(--bg); border: 1px solid var(--border); border-radius: 6px; color: var(--muted); font-family: 'Space Mono', monospace; font-size: 0.7rem; cursor: pointer; transition: all 0.15s; }
  .preset-btn:hover { border-color: var(--accent2); color: var(--accent2); }
  .preset-label { font-size: 0.62rem; color: var(--muted); }
  .urls-section { display: none; margin-bottom: 1.5rem; }
  .urls-section.show { display: block; }
  textarea { width: 100%; background: var(--bg); border: 1px solid var(--border); border-radius: 8px; padding: 0.85rem 1rem; color: var(--text); font-family: 'Space Mono', monospace; font-size: 0.72rem; outline: none; transition: border-color 0.2s; resize: vertical; min-height: 130px; line-height: 1.7; }
  textarea:focus { border-color: var(--accent); }
  .hint { font-size: 0.63rem; color: var(--muted); margin-top: 0.4rem; line-height: 1.5; }
  .format-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 0.75rem; margin-bottom: 1.5rem; }
  .format-option { position: relative; }
  .format-option input[type="checkbox"] { position: absolute; opacity: 0; width: 0; height: 0; }
  .format-option label { display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 1rem; background: var(--bg); border: 1px solid var(--border); border-radius: 10px; cursor: pointer; transition: all 0.2s; margin: 0; text-transform: none; letter-spacing: normal; font-size: 0.75rem; color: var(--muted); gap: 0.4rem; }
  .format-option input:checked + label { border-color: var(--accent); background: rgba(124,58,237,0.1); color: var(--text); }
  .format-icon { font-size: 1.5rem; line-height: 1; }
  .format-name { font-family: 'Unbounded', sans-serif; font-weight: 600; font-size: 0.75rem; }
  .btn { width: 100%; padding: 1rem; background: linear-gradient(135deg, var(--accent), #9333ea); border: none; border-radius: 10px; color: white; font-family: 'Unbounded', sans-serif; font-weight: 600; font-size: 0.85rem; letter-spacing: 0.05em; cursor: pointer; transition: all 0.2s; }
  .btn:hover { opacity: 0.9; transform: translateY(-1px); }
  .btn:disabled { opacity: 0.5; cursor: not-allowed; transform: none; }
  .log-card { background: var(--surface); border: 1px solid var(--border); border-radius: 16px; padding: 1.5rem; display: none; }
  .log-header { font-size: 0.65rem; letter-spacing: 0.2em; text-transform: uppercase; color: var(--muted); margin-bottom: 1rem; display: flex; align-items: center; gap: 0.5rem; }
  .dot { width: 6px; height: 6px; border-radius: 50%; background: var(--accent2); animation: pulse 1.5s infinite; }
  @keyframes pulse { 0%,100%{opacity:1}50%{opacity:0.3} }
  .log-body { font-size: 0.75rem; line-height: 1.8; color: var(--muted); max-height: 280px; overflow-y: auto; }
  .log-body .ok  { color: var(--success); }
  .log-body .err { color: var(--error); }
  .log-body .info{ color: var(--accent2); }
  .downloads { margin-top: 1rem; display: flex; flex-direction: column; gap: 0.5rem; }
  .dl-btn { display: flex; align-items: center; justify-content: space-between; padding: 0.75rem 1rem; background: rgba(16,185,129,0.08); border: 1px solid rgba(16,185,129,0.2); border-radius: 8px; color: var(--success); text-decoration: none; font-size: 0.75rem; transition: all 0.2s; }
  .dl-btn:hover { background: rgba(16,185,129,0.15); }
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <span class="tag">// tool</span>
    <h1>WEB<br>SCRAPER</h1>
    <p class="subtitle">extract content → txt / json</p>
  </div>
  <div class="card">
    <label>Website URL</label>
    <input type="text" id="url" placeholder="https://example.com/" />

    <label>Scraping mode</label>
    <div class="mode-toggle">
      <div class="mode-option">
        <input type="radio" name="mode" id="mode-crawl" value="crawl" checked onchange="onModeChange()">
        <label for="mode-crawl"><span class="mode-icon">🕷</span><span class="mode-name">AUTO CRAWL</span><span class="mode-desc">follows links automatically with a page limit</span></label>
      </div>
      <div class="mode-option">
        <input type="radio" name="mode" id="mode-section" value="section" onchange="onModeChange()">
        <label for="mode-section"><span class="mode-icon">📂</span><span class="mode-name">FULL SECTION</span><span class="mode-desc">recursively scrapes all pages within a URL prefix</span></label>
      </div>
      <div class="mode-option">
        <input type="radio" name="mode" id="mode-urls" value="urls" onchange="onModeChange()">
        <label for="mode-urls"><span class="mode-icon">📋</span><span class="mode-name">SPECIFIC URLs</span><span class="mode-desc">paste a list of exact pages to scrape</span></label>
      </div>
    </div>

    <div class="info-banner warn" id="bannerCrawl">
      ⚠️ <strong>Large sites can be slow.</strong> Use a page limit of 10–20 for a quick demo. For full sections, switch to the "Full Section" mode.
    </div>
    <div class="info-banner tip" id="bannerSection">
      📂 <strong>Full Section mode</strong> uses a real browser (Playwright) to render JavaScript and crawl every page under the given URL prefix. Slower but complete.
    </div>

    <div id="limitSection">
      <label>Page limit</label>
      <input type="number" id="pages" value="15" min="1" max="500" />
      <div class="limit-presets">
        <span class="preset-label">quick pick:</span>
        <button class="preset-btn" onclick="setLimit(10)">10 — demo</button>
        <button class="preset-btn" onclick="setLimit(25)">25 — normal</button>
        <button class="preset-btn" onclick="setLimit(50)">50 — large</button>
        <button class="preset-btn" onclick="setLimit(100)">100 — ⚠️ slow</button>
      </div>
    </div>

    <div class="urls-section" id="urlsSection">
      <label>URL list (one per line)</label>
      <textarea id="urlList" placeholder="https://example.com/
https://example.com/about/
https://example.com/faq/"></textarea>
      <p class="hint">💡 Paste the exact pages you need — the scraper will fetch only those.</p>
    </div>

    <label>Export format</label>
    <div class="format-grid">
      <div class="format-option"><input type="checkbox" id="fmt-txt" checked><label for="fmt-txt"><span class="format-icon">📄</span><span class="format-name">TXT</span></label></div>
      <div class="format-option"><input type="checkbox" id="fmt-json" checked><label for="fmt-json"><span class="format-icon">🗂</span><span class="format-name">JSON</span></label></div>
    </div>

    <button class="btn" id="startBtn" onclick="startParsing()">▶ START SCRAPING</button>
  </div>

  <div class="log-card" id="logCard">
    <div class="log-header"><div class="dot" id="dot"></div><span id="logTitle">processing...</span></div>
    <div class="log-body" id="logBody"></div>
    <div class="downloads" id="downloads"></div>
  </div>
</div>
<script>
function onModeChange() {
  const mode = document.querySelector('input[name="mode"]:checked').value;
  document.getElementById('bannerCrawl').className   = 'info-banner warn' + (mode==='crawl'   ? ' show' : '');
  document.getElementById('bannerSection').className = 'info-banner tip'  + (mode==='section' ? ' show' : '');
  document.getElementById('limitSection').style.display = mode==='crawl' ? 'block' : 'none';
  document.getElementById('urlsSection').className = 'urls-section' + (mode==='urls' ? ' show' : '');
}
function setLimit(n) { document.getElementById('pages').value = n; }
function log(msg, cls='') {
  const body = document.getElementById('logBody');
  const line = document.createElement('div');
  if (cls) line.className = cls;
  line.textContent = msg;
  body.appendChild(line);
  body.scrollTop = body.scrollHeight;
}
async function startParsing() {
  const url     = document.getElementById('url').value.trim();
  const mode    = document.querySelector('input[name="mode"]:checked').value;
  const pages   = parseInt(document.getElementById('pages').value) || 15;
  const urlList = document.getElementById('urlList').value.trim().split('\\n').map(u=>u.trim()).filter(Boolean);
  const formats = [];
  if (document.getElementById('fmt-txt').checked) formats.push('txt');
  if (document.getElementById('fmt-json').checked) formats.push('json');
  if (!url) { alert('Enter a URL'); return; }
  if (mode==='urls' && urlList.length===0) { alert('Enter at least one URL'); return; }
  if (formats.length===0) { alert('Select at least one format'); return; }
  document.getElementById('startBtn').disabled = true;
  document.getElementById('logCard').style.display = 'block';
  document.getElementById('logBody').innerHTML = '';
  document.getElementById('downloads').innerHTML = '';
  document.getElementById('logTitle').textContent = 'processing...';
  document.getElementById('dot').style.display = 'block';
  const modeLabel = {crawl:`crawl, limit ${pages} pages`, section:'full section (browser + JS)', urls:`${urlList.length} specific URLs`}[mode];
  log(`→ mode: ${modeLabel}`, 'info');
  log(`→ formats: ${formats.join(', ')}`, 'info');
  if (mode==='section') log('→ launching browser, this may take a minute...', 'info');
  try {
    const res = await fetch('/parse', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({url, mode, pages, url_list:urlList, formats})
    });
    const data = await res.json();
    if (data.error) { log(`✗ error: ${data.error}`, 'err'); }
    else {
      data.logs.forEach(l => log(l.msg, l.type==='ok'?'ok':l.type==='err'?'err':'info'));
      const dl = document.getElementById('downloads');
      data.files.forEach(f => {
        const a = document.createElement('a');
        a.className='dl-btn'; a.href=`/download/${f.name}`; a.download=f.name;
        a.innerHTML=`<span>⬇ download ${f.name}</span><span>${f.size}</span>`;
        dl.appendChild(a);
      });
      document.getElementById('logTitle').textContent = `done — ${data.files.length} file(s) ready`;
    }
  } catch(e) { log(`✗ ${e.message}`, 'err'); }
  document.getElementById('dot').style.display = 'none';
  document.getElementById('startBtn').disabled = false;
}
onModeChange();
</script>
</body>
</html>
"""

saved_files = {}

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

NOISE_TAGS = ['script', 'style', 'iframe', 'noscript', 'svg']
NOISE_EXACT = {
    'b-header', 'b-header--sticky', 'b-header__content',
    'b-footerCommonMenu', 'b-footerCommonMenu__item',
    'b-region', 'b-enterAccount', 'header__menu-row',
    'header__vertical-navigation', 'header__horizontal-navigation',
    'catalog-menu-main-container', 'lp-tooltip',
}
NOISE_PATTERNS = [
    'b-header', 'b-footer', 'b-region', 'b-enteraccount',
    'catalog-menu', 'header__menu', 'lp-tooltip',
    'js-regin', 'cookie', 'popup', 'modal', 'breadcrumb', 'advert',
]
CONTENT_SELECTORS = [
    '.i-mt45', '.b-content', '.b-container--main__inner',
    'article', 'main', '[class*="content"]', '[class*="article"]',
    '[class*="page-body"]', '[class*="text-block"]',
    '#content', '#main',
]


def clean_soup(soup):
    for tag in soup(NOISE_TAGS):
        tag.decompose()
    noisy = []
    for el in soup.find_all(True):
        el_classes = set(el.get('class') or [])
        el_id = (el.get('id') or '').lower()
        el_class_str = ' '.join(el_classes).lower()
        combined = el_id + ' ' + el_class_str
        if el_classes & NOISE_EXACT or any(p in combined for p in NOISE_PATTERNS):
            noisy.append(el)
    for el in noisy:
        try: el.decompose()
        except: pass
    return soup


def clean_lines(lines):
    result, prev = [], None
    for line in lines:
        if line == prev or re.match(r'^\d+$', line):
            continue
        result.append(line)
        prev = line
    return '\n'.join(result)


def extract_text(soup):
    for sel in CONTENT_SELECTORS:
        try:
            block = soup.select_one(sel)
            if block:
                lines = [l.strip() for l in block.get_text('\n').splitlines() if l.strip()]
                if len(lines) >= 3:
                    return clean_lines(lines)
        except: continue
    body = soup.find('body') or soup
    lines = [l.strip() for l in body.get_text('\n').splitlines() if l.strip()]
    return clean_lines(lines)


def get_links_from_html(base_url, html, prefix_filter=None):
    soup = BeautifulSoup(html, 'html.parser')
    links = set()
    domain = urlparse(base_url).netloc
    for a in soup.find_all('a', href=True):
        href = urljoin(base_url, a['href'])
        parsed = urlparse(href)
        clean = href.split('#')[0].split('?')[0]
        if parsed.netloc == domain and clean.startswith('http'):
            if prefix_filter is None or clean.startswith(prefix_filter):
                links.add(clean)
    return links


def fetch_simple(url):
    r = requests.get(url, headers=HEADERS, timeout=12)
    r.encoding = 'utf-8'
    html = r.text
    soup = BeautifulSoup(html, 'html.parser')
    title = soup.title.string.strip() if soup.title else url
    clean_soup(soup)
    text = extract_text(soup)
    return title, text, html


def fetch_playwright_section(root_url, prefix, logs):
    from playwright.sync_api import sync_playwright
    pages_data = []
    visited = set()
    to_visit = [root_url]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(user_agent=HEADERS['User-Agent'], locale='ru-RU')
        page = context.new_page()
        page.route('**/*.{png,jpg,jpeg,gif,webp,svg,woff,woff2,ttf}',
                   lambda route: route.abort())

        while to_visit:
            current = to_visit.pop(0)
            current_clean = current.split('#')[0].split('?')[0]
            if current_clean in visited:
                continue
            visited.add(current_clean)
            try:
                page.goto(current, wait_until='networkidle', timeout=30000)
                title = page.title()
                page.evaluate("""() => {
                    const sel = [
                        '.b-header','[class*="header"]','[class*="footer"]',
                        '[class*="cookie"]','[class*="popup"]','[class*="modal"]',
                        '[class*="lp-tooltip"]','[class*="b-region"]'
                    ];
                    sel.forEach(s => document.querySelectorAll(s).forEach(el => el.remove()));
                }""")
                raw_text = page.inner_text('body')
                html = page.content()
                lines = [l.strip() for l in raw_text.splitlines() if l.strip()]
                text = clean_lines(lines)
                pages_data.append({'url': current, 'title': title, 'text': text})
                logs.append({'msg': f'✓ [{len(pages_data)}] {title[:65]}', 'type': 'ok'})
                for link in get_links_from_html(root_url, html, prefix_filter=prefix):
                    clean = link.split('#')[0].split('?')[0]
                    if clean not in visited and link not in to_visit:
                        to_visit.append(link)
                time.sleep(0.3)
            except Exception as e:
                logs.append({'msg': f'✗ {current[:55]} — {str(e)[:50]}', 'type': 'err'})

        browser.close()
    return pages_data


def build_files(pages_data, formats, domain):
    files = []
    if 'txt' in formats:
        txt = ''.join(
            f"\n{'='*60}\n📄 {p['title']}\n🔗 {p['url']}\n{'='*60}\n{p['text']}\n"
            for p in pages_data
        )
        name = f"{domain}.txt"
        saved_files[name] = txt.encode('utf-8')
        files.append({'name': name, 'size': f"{len(txt.encode())//1024} KB"})

    if 'json' in formats:
        j = json.dumps(pages_data, ensure_ascii=False, indent=2)
        name = f"{domain}.json"
        saved_files[name] = j.encode('utf-8')
        files.append({'name': name, 'size': f"{len(j.encode())//1024} KB"})

    return files


@app.route('/')
def index():
    return render_template_string(HTML)


@app.route('/parse', methods=['POST'])
def parse():
    data      = request.json
    url       = data.get('url', '').strip()
    mode      = data.get('mode', 'crawl')
    max_pages = min(int(data.get('pages', 15)), 500)
    url_list  = data.get('url_list', [])
    formats   = data.get('formats', ['txt'])

    logs = []
    pages_data = []

    if mode == 'urls':
        for i, u in enumerate(url_list):
            try:
                title, text, _ = fetch_simple(u)
                pages_data.append({'url': u, 'title': title, 'text': text})
                logs.append({'msg': f'✓ [{i+1}/{len(url_list)}] {title[:65]}', 'type': 'ok'})
                time.sleep(0.5)
            except Exception as e:
                logs.append({'msg': f'✗ {u[:50]} — {str(e)[:40]}', 'type': 'err'})

    elif mode == 'section':
        parsed_root = urlparse(url)
        prefix = f"{parsed_root.scheme}://{parsed_root.netloc}{parsed_root.path}"
        if not prefix.endswith('/'):
            prefix += '/'
        logs.append({'msg': f'→ section root: {prefix}', 'type': 'info'})
        try:
            pages_data = fetch_playwright_section(url, prefix, logs)
        except Exception as e:
            return jsonify({'error': f'Playwright error: {str(e)}'})

    else:
        visited, to_visit = set(), [url]
        while to_visit and len(visited) < max_pages:
            current = to_visit.pop(0)
            if current in visited: continue
            visited.add(current)
            try:
                title, text, html = fetch_simple(current)
                pages_data.append({'url': current, 'title': title, 'text': text})
                logs.append({'msg': f'✓ [{len(visited)}/{max_pages}] {title[:65]}', 'type': 'ok'})
                for link in get_links_from_html(url, html):
                    if link not in visited and link not in to_visit:
                        to_visit.append(link)
                time.sleep(0.5)
            except Exception as e:
                logs.append({'msg': f'✗ {current[:50]} — {str(e)[:40]}', 'type': 'err'})

    if not pages_data:
        return jsonify({'error': 'No data retrieved. The site may be blocking requests.'})

    domain = urlparse(url).netloc.replace('www.', '').replace('.', '_')
    if mode == 'section':
        section_name = urlparse(url).path.strip('/').replace('/', '_') or 'root'
        domain = f"{domain}_{section_name}"

    files = build_files(pages_data, formats, domain)
    logs.append({'msg': f'→ total pages scraped: {len(pages_data)}', 'type': 'info'})
    return jsonify({'logs': logs, 'files': files})


@app.route('/download/<name>')
def download(name):
    if name not in saved_files:
        return 'File not found', 404
    ext  = name.split('.')[-1]
    mime = {'txt': 'text/plain', 'json': 'application/json'}.get(ext, 'application/octet-stream')
    return send_file(io.BytesIO(saved_files[name]), mimetype=mime, as_attachment=True, download_name=name)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"\n🚀 Scraper running at http://127.0.0.1:{port}\n")
    app.run(host='0.0.0.0', port=port, debug=False)
