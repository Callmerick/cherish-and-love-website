"""Check the committed files in CI without the source backup."""
from pathlib import Path
from xml.etree import ElementTree
from urllib.parse import urlsplit, unquote, urljoin
from bs4 import BeautifulSoup
import subprocess

base='https://callmerick.github.io/cherish-and-love-website/'
paths=[urlsplit(node.text).path.lstrip('/') for node in ElementTree.parse('sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
assert len(set(paths))==62
tracked=subprocess.check_output(['git','ls-files','-z']).decode().split(chr(0))
print('Tracked bytes',sum(Path(f).stat().st_size for f in tracked if f))
print('Media',sum(f.startswith(('web/','images/','fonts/')) for f in tracked))
broken=set()
n=0
for path in paths:
    s=BeautifulSoup((Path(path)/'index.html').read_text(),'html.parser')
    assert s.title and s.title.text.strip() and s.select_one('meta[name=description]')['content']
    assert not s.select('form,iframe,script:not([src]),[onclick]')
    urls=[s.select_one('meta[property="og:image"]')['content']]
    film={'':'videos/home.mp4','pages/our-story/':'videos/our-story.mp4'}.get(path)
    assert len(s.select('video')) == int(bool(film))
    if film:
        v=s.video
        assert urljoin(base+path,v['src']) == base+film
        assert v.has_attr('controls') and v.has_attr('playsinline')
        assert (not path and v.has_attr('muted') and v.has_attr('autoplay')) or (path and not v.has_attr('autoplay'))
        urls.append(v['poster'])
    urls.extend(t['src'] for t in s.select('[src]'))
    urls.extend(t['href'] for t in s.select('link[href]'))
    for t in s.select('img'):
        n+=1
        urls.extend(pair.strip().split()[0] for pair in t.get('srcset','').split(',') if pair.strip())
    for link in s.select('a[href]'):
        url=urljoin(base+path,link['href'])
        if url.startswith(base):
            if url[len(base):].split('#')[0] not in paths:broken.add(url)
        elif not url.startswith(('https://','mailto:')):broken.add(url)
    for ref in urls:
        url=urljoin(base+path,ref)
        if url==base+path:continue
        if not url.startswith(base) or unquote(url[len(base):]) not in tracked:broken.add(url)
print('Verified',len(paths),'pages and',n,'image elements')
print('Unresolved',len(broken),sorted(broken)[:10])
assert not broken
