"""Run python tools/prepare.py /path/to/unpacked-handoff to recover optional static assets."""
import csv
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(sys.argv[1]).resolve()
MANIFEST = json.loads((ROOT / 'manifest.json').read_text())
ORIGIN = 'https://cherishandlovegifts.com'
CDN = 'https://cdn.shopify.com/s/files/1/0710/2228/0946'


def recover(pair):
    url, name = pair
    target = (ROOT / name).resolve()
    if not target.is_relative_to(ROOT) or not name.startswith(('images/', 'assets/')):
        raise ValueError(name)
    if target.is_file() and target.stat().st_size:
        return
    url = url.replace(ORIGIN + '/cdn/shop/', CDN + '/')
    if not url.startswith(CDN + '/'):
        raise ValueError(url)
    target.parent.mkdir(exist_ok=True)
    temp = target.with_suffix(target.suffix + '.part')
    subprocess.run(['curl', '-fsS', '--retry', '2', '--max-time', '60',
                    '-o', str(temp), url], check=True)
    temp.replace(target)


def main():
    paths = {urlsplit(p['url']).path: p['file'] for p in MANIFEST['pages']}
    selected = {k: v for k, v in paths.items() if k in ('/', '/pages/our-story',
                '/blogs/news') or k.startswith(('/products/', '/blogs/news/'))}
    assert len(selected) == 62
    products = json.loads((ROOT / 'products.json').read_text())
    with (ROOT / 'products.csv').open(encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len(products) == 46
    def catalog(records):
        return {r['url']: (r['name'], r['price'], r['currency']) for r in records}
    assert catalog(rows) == catalog(products)
    for item in products:
        assert set(item['image_files']).issubset(MANIFEST['images'].values())
        assert selected[urlsplit(item['url']).path] == item['page_file']
    assets = dict(MANIFEST['images'])
    assets.update({k: v for k, v in MANIFEST['assets'].items()
                   if '/t/19/' in k and v.endswith('.css')})
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(recover, assets.items()))
    for name in assets.values():
        path = ROOT / name
        with path.open('rb') as f:
            start = f.read(128).lstrip()
        if name.startswith('images/'):
            if not start.startswith((b'\xff\xd8', b'GIF8', b'\x89PNG', b'RIFF')):
                raise ValueError(f'Unexpected image format: {name}')
        elif not start or start.startswith(b'<'):
            raise ValueError(f'Unexpected CSS response: {name}')
    missing = [file for file in selected.values() if not (ROOT / file).is_file()]
    print(f'{len(assets)} static files, {len(selected)} routes, {len(missing)} missing HTML files')
    if missing:
        sys.exit('Extract the pages folder into the input directory.')


if __name__ == '__main__':
    main()
