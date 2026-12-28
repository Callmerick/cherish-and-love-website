"""Prepare local originals, responsive copies and licensed font files."""
from prepare import ROOT, MANIFEST
import shutil, subprocess, json, tarfile, io
from pathlib import Path
from PIL import Image, ImageOps
from concurrent.futures import ThreadPoolExecutor

def process(name):
    path=Path(name)
    shutil.copyfile(ROOT/path,path)
    with Image.open(path) as im:
        if im.format=='GIF': return
        im=ImageOps.exif_transpose(im)
        for w in (360,720,1440):
            if im.width < w: break
            im.resize((w,round(im.height*w/im.width)),Image.Resampling.LANCZOS).save(
                f'web/{path.stem}-{w}.webp',quality=89,method=4)

def get(url):
    return subprocess.check_output(['curl','-fsSL',url])

if __name__=='__main__':
    for d in ('images','web','fonts'): Path(d).mkdir(exist_ok=True)
    for font in ('questrial','merriweather'):
        src=ROOT/'fonts'/font
        for name in ('LICENSE',f'files/{font}-latin-400-normal.woff2'):
            file=src/'package'/name
            if not file.exists():
                version=json.load(open(Path(__file__).with_name('fonts.json')))[font]
                archive=get(f'https://registry.npmjs.org/@fontsource/{font}/-/{font}-{version}.tgz')
                with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
                    file.parent.mkdir(parents=True,exist_ok=True)
                    file.write_bytes(tar.extractfile('package/'+name).read())
            shutil.copyfile(file,Path('fonts')/(font+'-LICENSE.txt' if name=='LICENSE' else font+'.woff2'))
    with ThreadPoolExecutor(3) as pool: list(pool.map(process,MANIFEST['images'].values()))
