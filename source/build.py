"""Build the LingyiWheel web bundle and APK assets.

SPDX-License-Identifier: GPL-3.0-only
Copyright (C) 2026 ASDYYU
"""

import gzip
import pathlib
import re
from zopfli import gzip as zgzip

ROOT = pathlib.Path('.')
base = (ROOT / 'base.html').read_text(encoding='utf8')
pretty = (ROOT / 'pretty.js').read_text(encoding='utf8')
pretty_min = (ROOT / 'pretty.min.js').read_text(encoding='utf8')
game_min = (ROOT / 'game.min.js').read_text(encoding='utf8')
css = (ROOT / 'miuix.css').read_text(encoding='utf8')
js = (ROOT / 'miuix.js').read_text(encoding='utf8')
chrome = (ROOT / 'chrome.html').read_text(encoding='utf8')

ALPHA = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ.-:+=^!/*?&>()[]{}@%$#~'


def z85(data: bytes) -> str:
    out = []
    i = 0
    while i + 4 <= len(data):
        v = int.from_bytes(data[i:i + 4], 'big')
        chars = []
        for _ in range(5):
            chars.append(ALPHA[v % 85])
            v //= 85
        out.extend(reversed(chars))
        i += 4
    rem = len(data) - i
    if rem:
        chunk = data[i:] + b'\0' * (4 - rem)
        v = int.from_bytes(chunk, 'big')
        chars = []
        for _ in range(5):
            chars.append(ALPHA[v % 85])
            v //= 85
        chars = list(reversed(chars))
        out.extend(chars)
    return ''.join(out)


def encode_bundle(source: str) -> str:
    raw = source.encode('utf8')
    compressed = zgzip.compress(raw, 9)
    return z85(len(compressed).to_bytes(4, 'big') + compressed)


def minify_css(text: str) -> str:
    text = re.sub(r'/\*[\s\S]*?\*/', '', text)
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\s*([{};:,>])\s*', r'\1', text)
    return text.strip()


def minify_js(text: str) -> str:
    lines = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith('//'):
            continue
        lines.append(line)
    return ' '.join(lines)


def minify_html(text: str) -> str:
    return re.sub(r'>\s+<', '><', text.strip())


OLD_TOP = '''<div class="top">
<div class="brand" id="brand">灵异复苏·转盘人生</div>
<div class="nav">
<button data-panel="codex">图鉴</button>
<button data-panel="archive">存档</button>
<button data-panel="history">战绩</button><button data-panel="ghosts">鬼录</button>
<button id="resetBtn">重置</button>
</div>
</div>'''

NEW_TOP = '''<div class="miu-top">
<div class="brand" id="brand">灵异复苏·转盘人生</div>
<span class="miu-ver-chip">v0.12</span>
</div>'''

GAME_MENU = '''<div class="miu-list">
  <button class="miu-row" id="logBtn" data-panel="archive" type="button">
    <span class="miu-row-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3.8h7l4 4V20a1.2 1.2 0 0 1-1.2 1.2H7A1.2 1.2 0 0 1 5.8 20V5A1.2 1.2 0 0 1 7 3.8z"/><path d="M14 3.8V8h4M9 12h6M9 16h6"/></svg></span>
    <span class="miu-row-body"><span class="miu-row-title">日志</span><span class="miu-row-sub">图鉴 · 存档 · 战绩 · 鬼录</span></span>
    <svg class="miu-row-chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 5 7 7-7 7"/></svg>
  </button>
  <button class="miu-row" id="gameWorldBtn" type="button">
    <span class="miu-row-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M3.7 12h16.6M12 3.5c2.5 2.4 3.8 5.2 3.8 8.5s-1.3 6.1-3.8 8.5c-2.5-2.4-3.8-5.2-3.8-8.5S9.5 5.9 12 3.5z"/></svg></span>
    <span class="miu-row-body"><span class="miu-row-title">世界设定</span><span class="miu-row-sub">红月之后，灵异复苏</span></span>
    <svg class="miu-row-chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 5 7 7-7 7"/></svg>
  </button>
</div>'''

OLD_WHEEL_TOOLS = '<div class="tools"><span class="save-tag" id="saveTag">进度自动保存</span><button id="soundBtn">音效 开</button></div>'
NEW_WHEEL_TOOLS = GAME_MENU + '\n<div class="tools"><span class="save-tag" id="saveTag">进度自动保存</span></div>'
OLD_CHOICE_TOOLS = '<div class="tools"><button id="soundBtn2">音效 开</button></div>'

COPY_BTN = '<button id="copyBtn" class="copy">复制命格</button>\n<button id="againBtn">重新开始</button>\n<button id="sealBtn" class="ghost">封存档案</button>'
OLD_FINAL_ACTIONS = '<button id="againBtn">重新开始</button>\n<button id="sealBtn" class="ghost">封存档案</button>'

OLD_SHEET = '''<div class="sheet" id="sheet">
<div class="sheet-inner">
<div class="sheet-head"><h3 id="sheetTitle"></h3><button id="sheetClose">关闭</button></div>
<div id="sheetBody"></div>
</div>
</div>'''

NEW_SHEET = '''<div class="sheet" id="sheet">
<div class="sheet-inner">
  <div class="sheet-top">
    <div class="sheet-head">
      <button id="sheetClose" class="miu-back" type="button" aria-label="返回"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button>
      <h3 id="sheetTitle"></h3>
      <span class="miu-head-pad"></span>
    </div>
    <div class="sheet-tabs">
      <button type="button" data-panel="codex">图鉴</button>
      <button type="button" data-panel="archive">存档</button>
      <button type="button" data-panel="history">战绩</button>
      <button type="button" data-panel="ghosts">鬼录</button>
    </div>
  </div>
  <div id="sheetBody"></div>
</div>
</div>'''

# Build base template modifications.
html = base
chrome = minify_html(chrome)
html = html.replace('<title>灵异复苏·转盘人生 v0.10</title>', '<title>灵异复苏·转盘人生 v0.12</title>')
html = html.replace('<div id="ver">版本 0.10</div>', '<div id="ver">版本 0.12</div>')

for old in (OLD_TOP, OLD_WHEEL_TOOLS, OLD_CHOICE_TOOLS, OLD_FINAL_ACTIONS, OLD_SHEET):
    assert old in html, old[:80]

html = html.replace(OLD_TOP, NEW_TOP, 1)
html = html.replace(OLD_WHEEL_TOOLS, NEW_WHEEL_TOOLS, 1)
html = html.replace(OLD_CHOICE_TOOLS, '', 1)
html = html.replace(OLD_FINAL_ACTIONS, COPY_BTN, 1)
html = html.replace(OLD_SHEET, NEW_SHEET, 1)

# Replace audio element with the complete BGM file.
html = re.sub(r'<audio[\s\S]*?</audio>',
              '<audio id="bgm" loop preload="auto" playsinline style="display:none" src="bgm.m4a"></audio>',
              html, count=1)

# Chrome: cover, world, bottom navigation, about page and toast.
html = html.replace('<audio id="bgm"', chrome + '\n<audio id="bgm"', 1)

# Inject the Miuix overrides last so they win over the legacy inline styles.
html = html.replace('</style>', minify_css(css) + '\n</style>', 1)
html = html.replace('</body>', '<script>' + minify_js(js) + '</script>\n</body>', 1)

B = encode_bundle(pretty_min)
html_single = re.sub(r'(<script>\(function\(\)\{var B=")[^"]*(")', lambda m: m.group(1) + B + m.group(2), html, count=1)

# APK version: remove the compressed loader and load external assets instead.
loader_re = re.compile(r'<script>\(function\(\)\{var B="[^"]*";.*?</script>', re.S)
html_ext, n = loader_re.subn('<script src="game.js"></script>', html, count=1)
assert n == 1, n

(ROOT / 'index.v0.12.html').write_text(html_single, encoding='utf8')
(ROOT / 'apk-index.html').write_text(html_ext, encoding='utf8')
(ROOT / 'game.js').write_text(game_min, encoding='utf8')
print('single bytes', len(html_single.encode('utf8')), 'B chars', len(B))
print('external html bytes', len(html_ext.encode('utf8')), 'game.js bytes', len(game_min.encode('utf8')))
