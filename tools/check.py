"""Run with python tools/check.py ../source, optionally followed by a deployed base URL."""
from pathlib import Path
from urllib.parse import urljoin,urlsplit,unquote
import csv,sys,threading,http.server,os,json,shutil
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from xml.etree import ElementTree
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
root=Path.cwd()
if len(sys.argv)>2: base=sys.argv[2].rstrip('/')+'/'
else:
    os.chdir(root.parent)
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Quiet)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}/{root.name}/'
items={urlsplit(x['url']).path.strip('/')+'/':x for x in csv.DictReader((root/sys.argv[1]/'products.csv').open(encoding='utf-8-sig'))}
paths=[urlsplit(x.text).path.lstrip('/') for x in ElementTree.parse(root/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
assert len(set(paths))==62 and len(items)==46
errors=[]; links=set(); count=0
def error(msg):errors.append(str(msg));print('FAIL',str(msg)[:150],flush=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--no-sandbox'])
    t=b.new_page(viewport={'width':390,'height':844})
    t.set_default_timeout(4500)
    t.on('pageerror',error)
    t.on('console',lambda m:error(m.text) if m.type=='error' else None)
    t.on('response',lambda r:error(str(r.status)+' '+r.url) if r.status>=400 else None)
    t.on('request',lambda r:error(r.url) if r.url.startswith('http') and not r.url.startswith(base) else None)
    for path in paths:
        try:
            assert t.goto(base+path,timeout=25000).status==200
            info=t.evaluate("""async()=>{const imgs=[...document.images];await Promise.all(imgs.map(i=>{i.loading='eager';return i.decode().catch(()=>{})}));return [imgs.length,imgs.filter(i=>!i.naturalWidth).map(i=>i.src),document.documentElement.scrollWidth,[...document.links].map(a=>a.href),document.querySelector('meta[property="og:image"]').content,document.querySelector('meta[name="description"]').content]}""")
            count+=info[0]
            if info[1] or info[2]>392:error((path,info[1],info[2]))
            links.update(info[3])
            assert (root/'images'/unquote(info[4].split('/')[-1])).is_file() and info[5] and t.title()!='Amazon'
            assert not t.locator('form,video,iframe,[href*="/cart"],[href*="/account"],[href*="/checkout"]').count()
            if path in items:
                item=items[path]
                assert t.locator('.product__title h1').inner_text().strip()==item['name']
                prices=t.locator('.price-item:visible').all_inner_texts()
                assert any('$'+item['price'] in price for price in prices),prices
            if path=='products/amethyst-grande-glass-cup/':
                for btn in t.locator('.thumbs button').all():
                    btn.click()
                    assert btn.get_attribute('aria-pressed')=='true'
                t.locator('.zoom').click();t.locator('dialog button').click()
            if path=='':
                assert t.locator('#catalog [data-groups]').count()==46
                t.locator('.phone summary').click();t.locator('.phone a').last.click()
                t.wait_for_timeout(200)
                assert t.locator('#catalog [data-groups]:visible').count()==15
                t.locator('.phone summary').click();t.locator('.phone a').nth(3).click()
                for btn in t.locator('.slider-button--next:visible').all():
                    btn.click();t.wait_for_timeout(500)
            if path=='blogs/news/':assert t.locator('.blog-articles__article').count()==13
        except Exception as exc:error((path,repr(exc)))
    for l in links:
        if l.startswith(base):
            if l[len(base):].split('#')[0] not in paths:error(l)
        elif not l.startswith(('https://','mailto:')):error(l)
    print(len(paths),'routes',count,'images',len(links),'links',len(errors),'failures',flush=True)
    b.close()
sys.exit(bool(errors))
