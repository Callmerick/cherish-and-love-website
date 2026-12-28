"""Restore missing local assets during a partial transfer. Never replace existing assets."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import re, json, hashlib, io, tarfile, subprocess
from PIL import Image,ImageOps

expected=json.loads(Path('tools/remaining.json').read_text())
def get(url):
    p=subprocess.run(['curl','--fail','-Ls','--max-time','20',url],capture_output=True)
    if not p.returncode:return p.stdout

def restore(name):
    file=Path(name)
    if file.exists() or not name.startswith('images/'):return
    original=re.sub('-[a-f0-9]{8}(?=\\.[^.]+$)','',file.name)
    folders=['files','articles','collections','products']
    if 'thumbnail.' in original:folders=['files/preview_images','products','files','videos']
    for folder in folders:
        data=get('https://cdn.shopify.com/s/files/1/0710/2228/0946/'+folder+'/'+original)
        if not data:continue
        try: Image.open(io.BytesIO(data)).verify()
        except Exception:continue
        sha=hashlib.sha1(('blob %d'%len(data)).encode()+b'\0'+data).hexdigest()
        if sha==expected[name]:
            file.write_bytes(data)
            return
        print('Different version',name,folder,len(data))
    print('Missing original',file)

for font,version in json.loads(Path('tools/fonts.json').read_text()).items():
    Path('fonts').mkdir(exist_ok=True)
    data=get(f'https://registry.npmjs.org/@fontsource/{font}/-/{font}-{version}.tgz')
    with tarfile.open(fileobj=io.BytesIO(data)) as tf:
        for entry,target in [('LICENSE','-LICENSE.txt'),('files/'+font+'-latin-400-normal.woff2','.woff2')]:
            path=Path('fonts/'+font+target)
            content=tf.extractfile('package/'+entry).read()
            assert hashlib.sha1(('blob %d'%len(content)).encode()+b'\0'+content).hexdigest()==expected[str(path)]
            if not path.exists():path.write_bytes(content)
with ThreadPoolExecutor(4) as pool:list(pool.map(restore,expected))
def resize(src):
    for w in (360,720,1440):
        target=Path(f'web/{src.stem}-{w}.webp')
        if str(target) not in expected or target.exists():continue
        with Image.open(src) as im:
            im=ImageOps.exif_transpose(im)
            im.resize((w,round(im.height*w/im.width)),Image.Resampling.LANCZOS).save(target,quality=89,method=4)
with ThreadPoolExecutor(3) as pool:list(pool.map(resize,Path('images').iterdir()))
missing=[f for f in expected if not Path(f).exists()]
print(len(missing),'files unresolved',flush=True)
print(*missing,sep='\n')
