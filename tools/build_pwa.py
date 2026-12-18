#!/usr/bin/env python3
"""Збирає PWA (для iOS/будь-якого браузера) у каталог site/ з файлів Android-додатка.
Використання: python3 tools/build_pwa.py [out_dir]"""
import hashlib, json, pathlib, shutil, sys

root = pathlib.Path(__file__).resolve().parent.parent
assets = root / 'app/src/main/assets'
out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else root / 'site'
if out.exists():
    shutil.rmtree(out)
out.mkdir(parents=True)

html = (assets / 'index.html').read_text(encoding='utf-8')
data = (assets / 'data.js').read_bytes()
imgs_bytes = b''.join(p.read_bytes() for p in sorted((assets / 'img').glob('*'))) if (assets / 'img').is_dir() else b''
ver = hashlib.sha1(data + html.encode() + imgs_bytes).hexdigest()[:10]

head = ('<link rel="manifest" href="manifest.webmanifest">\n'
        '<link rel="apple-touch-icon" href="icon-180.png">\n'
        '<meta name="apple-mobile-web-app-capable" content="yes">\n'
        '<meta name="mobile-web-app-capable" content="yes">\n'
        '<meta name="apple-mobile-web-app-title" content="ATC Тест">\n'
        '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n'
        '<meta name="theme-color" content="#0f2a47">\n')
reg = ("<script>if('serviceWorker' in navigator)window.addEventListener('load',function(){"
       "navigator.serviceWorker.register('sw.js').catch(function(){})});</script>\n")
assert '</head>' in html and '</body>' in html
html = html.replace('</head>', head + '</head>', 1).replace('</body>', reg + '</body>', 1)
# під чорний прозорий статус-бар iOS: відступ під "чубчик"
html = html.replace('header{position:sticky;top:0;', 'header{position:sticky;top:0;padding-top:calc(12px + env(safe-area-inset-top))!important;', 1)

(out / 'index.html').write_text(html, encoding='utf-8')
(out / 'data.js').write_bytes(data)
img_dir = assets / 'img'
img_files = []
if img_dir.is_dir():
    shutil.copytree(img_dir, out / 'img')
    img_files = sorted('img/' + p.name for p in img_dir.iterdir() if p.is_file())
(out / 'manifest.webmanifest').write_text(json.dumps({
    "name": "ATC Тест", "short_name": "ATC Тест", "lang": "uk",
    "start_url": "./", "scope": "./", "display": "standalone",
    "background_color": "#0f2a47", "theme_color": "#0f2a47",
    "icons": [
        {"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]
}, ensure_ascii=False, indent=1), encoding='utf-8')
(out / 'sw.js').write_text("""const C='atctest-%s';
const FILES=['./','index.html','data.js','manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png'].concat(%s);
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET')return;
  e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request)));
});
""" % (ver, json.dumps(img_files)), encoding='utf-8')

# іконки
from PIL import Image, ImageDraw, ImageFont
def icon(size):
    im = Image.new('RGB', (size, size), '#0f2a47')
    d = ImageDraw.Draw(im)
    font = None
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
              '/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf'):
        if pathlib.Path(p).exists():
            font = ImageFont.truetype(p, int(size * 0.34)); break
    font = font or ImageFont.load_default()
    d.text((size / 2, size * 0.47), 'ATC', fill='white', font=font, anchor='mm')
    d.rectangle([size * 0.22, size * 0.68, size * 0.78, size * 0.72], fill='#5aa2ee')
    return im
for s in (180, 192, 512):
    icon(s).save(out / f'icon-{s}.png')
print('PWA ->', out, 'cache', ver)
