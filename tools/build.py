"""Convert the selected December capture. Run from repository root."""
from prepare import ROOT, MANIFEST, ORIGIN
from bs4 import BeautifulSoup as Soup, Comment
from pathlib import Path
from PIL import Image
from urllib.parse import urlsplit,unquote,urljoin
from hashlib import sha256
from html import escape as esc
from copy import deepcopy
import json,sys,re,os
from collections import defaultdict
BASE=(sys.argv[2] if len(sys.argv)>2 else 'https://callmerick.github.io/cherish-and-love-website').rstrip('/')+'/'
routes={urlsplit(p['url']).path:ROOT/p['file'] for p in MANIFEST['pages']}
pages={k:v for k,v in routes.items() if k in ('/','/pages/our-story','/blogs/news') or k.startswith(('/products/','/blogs/news/'))}
def read(k):return Soup(routes[k].read_bytes(),'lxml',from_encoding='utf8')
def fragment(s):return Soup(s,'html.parser')
def drop(s,sel):
    for x in s.select(sel):
        if x.parent:x.decompose()
def filename(url):return unquote(urlsplit(url).path.split('/')[-1])
images={filename(k):v for k,v in MANIFEST['images'].items()}
css={filename(k):v for k,v in MANIFEST['assets'].items() if (ROOT/v).exists()}
logo=images['CL_logo-removebg-preview.png']
poster=next(v for k,v in images.items() if k.startswith('4f4d8') and '_2048' not in k)
founder=images['Thumbnail_Photo_2.png']
issues=set()
def image(url):
    original=filename(url)
    if original in images:return images[original]
    key=re.sub(r'_\d*x\d*(?=\.)','',original)
    if key in images:return images[key]
    if original.startswith('CL_logo_'):return logo
    f='web/'+sha256(url.encode()).hexdigest()[:12]+'.webp'
    if Path(f).exists():return f
    issues.add(('image',route,original[:36]))
def variants(path):
    return [(w,f'web/{Path(path).stem}-{w}.webp') for w in (360,720,1440) if Path(f'web/{Path(path).stem}-{w}.webp').exists()]
def meta(s,key):
    tag=s.find('meta',property='og:'+key)
    return tag.get('content','').strip() if tag else ''
def product_cards():
    cards={}; sets=defaultdict(list)
    for k in routes:
        if k.startswith('/collections/'):
            for li in read(k).select('#product-grid > li'):
                a=li.select_one('a[href*="/products/"]')
                if not a:continue
                path='/products/'+a['href'].split('/products/')[-1].split('?')[0]
                if path in pages:
                    cards.setdefault(path,li.extract())
                    sets[path].append(k.split('/')[-1])
    assert len(cards)==46,len(cards)
    box=fragment('<section class="page-width" id="catalog"><h2>All Products</h2><ul class="grid product-grid grid--4-col-desktop grid--2-col-tablet-down" role="list"></ul></section>')
    for p,card in cards.items():
        card['data-groups']=' '.join(sets[p]);box.ul.append(card)
    return box
def extend_blog(s):
    grid=s.select_one('.blog-articles')
    extra=[]
    for k in pages:
        if not k.startswith('/blogs/news/') or grid.find('a',href=k):continue
        post=read(k);card=deepcopy(grid.div)
        for a in card.select('a'):
            a['href']=k;a.string=post.main.h1.get_text(strip=True)
        for time in card.select('time'):time.replace_with(deepcopy(post.main.time))
        for img in card.select('img'):img.replace_with(deepcopy(post.main.img))
        for p in card.select('p'):p.string=meta(post,'description')
        extra.append((post.main.time['datetime'],card))
    for _,card in sorted(extra,reverse=True):grid.append(card)
    drop(s,'.pagination-wrapper')
def gallery(s):
    g=s.select_one('media-gallery')
    imgs=[x.img.extract() for x in g.select('.product__media-item') if x.img]
    assert imgs
    box=fragment('<div class="gallery"><button class="zoom" aria-label="Enlarge image"></button><div class="thumbs"></div></div>')
    box.button.append(deepcopy(imgs[0]))
    for n,img in enumerate(imgs,1):
        b=s.new_tag('button',attrs={'aria-label':f'Image {n}','aria-pressed':str(n==1).lower()})
        b.append(img);box.select_one('.thumbs').append(b)
    g.clear();g.append(box)
    s.body.append(fragment('<dialog><button aria-label="Close">×</button></dialog>'))
def layout(s):
    drop(s,'script,iframe,noscript,template,form,cart-notification,product-modal,product-form,product-recommendations,share-button,.product__tax,.product__view-details,.footer__payment,.announcement-bar-section,body > section,body > ul,.shopify-app-block,.product__pickup-availabilities,.quick-add,.pagination-wrapper')
    for x in s.find_all(string=lambda t:isinstance(t,Comment)):x.extract()
    header=s.select_one('.section-header header')
    brand=header.select_one('.header__heading-link').extract()
    header.clear()
    nav=fragment('''<details class="phone"><summary aria-label="Menu">☰</summary></details><nav class="links">
    <a href="/">Home</a><a href="/pages/our-story">Our Story</a><a href="/blogs/news">Our Blogs</a><a href="/collections/all">All Products</a><a href="/collections/most-popular">Most Popular</a></nav>''')
    nav.details.append(deepcopy(nav.nav));header.append(brand);header.append(nav)
    for a in s.footer.select('a'):
        if 'shopify.com' in a.get('href',''):(a.find_parent('small') or a).decompose()
    for item in s.footer.select('li'):
        if item.a and item.a['href']=='/policies/contact-information':item.a['href']='mailto:info.cherishandlovegifts@gmail.com'
        elif item.a and item.a['href'].startswith(('/policies/','/pages/data-')):item.decompose()
    for block in s.footer.select('.footer-block'):
        if not block.a:block.decompose()
    for v in s.select('video'):
        pic=poster if '4f4d8' in str(v) else founder
        v.replace_with(s.new_tag('img',src=pic,attrs={'class':'poster','alt':'Cherish And Love'}))
    for b in s.select('.Avada-Tool__CTAButton button'):
        b.name='span'
    for a in s.select('a'):
        if 'myshopify.com' in a.get('href','') or a.get_text(strip=True).lower()=='shop now':a['href']='/collections/all'

        href=a.get('href','').strip()
        if not href or href.startswith('#'):continue
        if 'info.cherishandlovegifts@gmail.com' in href:href='mailto:info.cherishandlovegifts@gmail.com'
        link=urlsplit(urljoin(ORIGIN+route,href))
        if link.hostname not in ('cherishandlovegifts.com','www.cherishandlovegifts.com'):
            a['href']=href;continue
        path=link.path.rstrip('/') or '/'
        if path in pages:a['href']=prefix+(path.strip('/')+'/' if path!='/' else '')
        elif path.startswith('/collections/'):
            group=path.split('/')[-1]
            a['href']=prefix+'#catalog-'+group
        else:
            issues.add(('link',path));a.unwrap()
    for img in s.select('img'):
        src=img.get('src','')
        if not src:img.decompose();continue
        if 'poster' in img.get('class',[]) and route=='/':img['class'].append('hero')
        path=src if src.startswith('images/') else image(src)
        if not path:img.decompose();continue
        vs=variants(path)
        img['src']=prefix+(vs[min(len(vs)-1,1)][1] if vs else path)
        if vs:
            with Image.open(path) as im:width=im.width
            img['srcset']=', '.join(f'{prefix}{f} {w}w' for w,f in vs)+f', {prefix}{path} {width}w' if width>vs[-1][0] else ', '.join(f'{prefix}{f} {w}w' for w,f in vs)
            img['sizes']='(max-width: 749px) 94vw, 55vw' if img.find_parent('media-gallery') else img.get('sizes','90vw')
        else:img.attrs.pop('srcset',None)
        if img.find_parent(class_='thumbs'):img['sizes']='85px'
        img['loading']='eager' if img.find_parent(['header','media-gallery']) or 'poster' in img.get('class',[]) else 'lazy'
        img.attrs.setdefault('alt','')
    for x in s.find_all(True):
        for key in list(x.attrs):
            if key.startswith(('on','data-')) and key!='data-groups':del x[key]
        if 'class' in x.attrs:x['class']=[c for c in x['class'] if c not in ('scroll-trigger','animate--slide-in','animate--fade-in')]
def build():
    s=read(route)
    title=meta(s,'title')
    if route.startswith('/blogs/news/'):title=s.main.h1.get_text(strip=True)
    if route.startswith('/products/'):
        title=s.select_one('.product__title h1').get_text(strip=True);gallery(s)
    if route=='/':s.main.append(product_cards())
    if route=='/blogs/news':extend_blog(s)
    desc=meta(s,'description') or title
    social=image(meta(s,'image')) if meta(s,'image') else None
    social=social or logo
    if 'cherish' not in title.lower():title+=' – Cherish and Love'
    styles=[]
    for tag in s.select('link[href],style'):
        if tag.name=='link':
            key=filename(tag['href'])
            if key in css and not re.search('cart|payment|pickup|predictive|newsletter|search|quick-order|quantity',key):
                f=Path(css[key]);target=Path('assets/css')/f.name
                target.write_text((ROOT/f).read_text().replace('url(./sparkle.gif)','none'))
                val=f'<link rel="stylesheet" href="{prefix}{target}">'
                if val not in styles:styles.append(val)
        else:
            value=re.sub(r'@font-face\s*\{[^}]*\}','',tag.text)
            if 'buyer-consent' not in value and 'cart-notification' not in value:styles.append('<style>'+value+'</style>')
        tag.decompose()
    if route == '/':
        styles=[x.replace("video {\nwidth: 90%;\n!max-width: 1200px;\nmax-height: 800px;\ndisplay: block;\nmargin: 0 auto;\nobject-fit: cover;\n#max-width: 1200px;\n}", 'video.home-hero { display:block; width:90%; max-width:none; height:auto; max-height:800px; margin:0 auto; object-fit:cover; object-position:center; }') for x in styles]
    layout(s)
    # Only the two pages with restored video get players. Keep other poster images.
    if route in ('/', '/pages/our-story'):
        player = '<video aria-label="Cherish and Love" autoplay="" class="home-hero" height="1200" loop="" muted="" playsinline="" poster="./web/4f4d8bdd1c964eedad9581ca4e8999df.thumbnail.0000000000-a660ba2b-720.webp" preload="metadata" src="./videos/home.mp4" width="900"></video>' if route == '/' else '<video aria-label="Our Story – Cherish and Love" autoplay="" class="feature-film story-film" controls="" height="720" loop="" muted="" playsinline="" poster="../../web/Thumbnail_Photo_2-24ac4288-1440.webp" preload="metadata" src="../../videos/our-story.mp4" width="1280"></video>'
        s.select_one('main img.poster').replace_with(fragment(player))
    url=BASE+route.strip('/')+('/' if route!='/' else '')
    s.head.clear()
    s.head.append(fragment(f'''<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title>
    <meta name="description" content="{esc(desc)}"><link rel="canonical" href="{url}"><link rel="icon" href="{prefix}{logo}">
    <meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{BASE+social}"><meta property="og:type" content="{'article' if route.startswith('/blogs/news/') else 'website'}"><meta name="twitter:card" content="summary_large_image">
    {''.join(styles)}<link rel="stylesheet" href="{prefix}assets/css/display.css"><script defer src="{prefix}assets/js/display.js"></script>'''))
    target=Path(route.strip('/'))/'index.html';target.parent.mkdir(exist_ok=True,parents=True)
    target.write_text('<!doctype html>\n'+str(s.html))
for route in pages:
    prefix='../'*len(route.strip('/').split('/')) if route!='/' else './'
    build()
print(sorted(issues))

domain='https://cherishandlovegifts.com/'
urls=[domain+p.strip('/')+('/' if p!='/' else '') for p in pages]
Path('sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls)+'</urlset>\n')
Path('robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+BASE+'sitemap.xml\n')
Path('404.html').write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found – Cherish and Love</title><meta name="robots" content="noindex">
<base href="{BASE}"><link rel="stylesheet" href="assets/css/display.css"><style>body{{font:18px Questrial,sans-serif;text-align:center;margin:12vh 6vw;color:#332d27}}h1{{font:32px Merriweather,serif}}a{{color:inherit;display:inline-block;margin:1em}}</style></head><body><img alt="Cherish and Love" width="120" src="{logo}"><h1>We couldn’t find that page.</h1><p>The link may have changed.</p><a href="./">Home</a><a href="./#catalog-all">All Products</a></body></html>""")
