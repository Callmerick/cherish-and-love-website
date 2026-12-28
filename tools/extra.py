from prepare import ROOT
from pathlib import Path
from hashlib import sha256
import re,html,subprocess
from PIL import Image
for page in ROOT.glob('pages/blogs*.html'):
    for url in set(map(html.unescape,re.findall(r'src="(https://lh7-rt.googleusercontent.com/[^"]+)"',page.read_text()))):
        tmp=Path('web')/(sha256(url.encode()).hexdigest()[:12]+'.webp')
        if not tmp.exists() and not subprocess.call(['curl','-fsSL','--max-time','15',url,'-o',str(tmp)]):
            with Image.open(tmp) as im: im.save(tmp,format='WEBP',quality=92)
        print(page.name,tmp,tmp.exists())
