"""Build the gallery into dist/design, with a kit to download. Only files in design/ go in."""
from pathlib import Path
import hashlib, json, re, shutil, zipfile, sys

root=Path(__file__).resolve().parents[1]
out=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root.parent/'dist/design'
if root in out.parents or out==root:
    raise ValueError('Choose a build directory outside design/')
out.mkdir(parents=True,exist_ok=True)
assets=out/'assets'
brand=root.parent/'BRAND.md'
shutil.copyfile(brand,out/'BRAND.md')
allowed={'.css','.py','.js','.md','.woff2','.otf','.ttf','.png','.webp','.mp4','.glb','.svg','.txt','.json','.wav','.html'}
files=[]
for folder in ['typography','identity','objects','tokens','tools','gallery']:
    files.extend(p for p in (root/folder).rglob('*') if p.is_file())
files.extend(root.glob('*.md'))
files=[p for p in sorted(files) if p.suffix in allowed and not any(s.startswith('.') for s in p.relative_to(root).parts)]
manifest={}
for p in files:
    if p.resolve()!=p or root not in p.resolve().parents:raise ValueError(p)
    rel=p.relative_to(root).as_posix()
    manifest[rel]=hashlib.sha256(p.read_bytes()).hexdigest()
    if p.suffix=='.md':
        for link in re.findall(r'\]\(([^)]+)\)',p.read_text()):
            if '://' not in link and (p.parent/link).resolve() not in [*files,brand]: raise ValueError(f'{rel}: {link}')
    if p.parts[-2]!='gallery':
        (assets/rel).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(p,assets/rel)
for name in ['index.html','app.js','style.css']:
    shutil.copyfile(root/'gallery'/name,out/name)
def read(name):return json.loads((root/name).read_text())
objects=sorted([read(p) for p in root.glob('objects/*/object.json')],key=lambda x:x['id'])
for key in ('id','slug'):
    if len({x[key] for x in objects})!=len(objects):raise ValueError(key)
for ob in objects:
    folder='objects/'+ob['slug']+'/'
    for _,stem in ob['views']:
        if stem=='turn':
            assert folder+'computer.glb' in manifest
            for i in range(ob['frames']):assert folder+f'turn/{i:02}.webp' in manifest
        else:
            for suffix in ['.png','.webp']:assert folder+stem+suffix in manifest
            data=(root/(folder+stem+'.png')).read_bytes()
            assert data[25]==6,'Expected RGBA PNG'
            ob.setdefault('dimensions',{})[stem]=[int.from_bytes(data[i:i+4],'big') for i in (16,20)]
palette=read('tokens/palette.json')
css=':root {\n'+''.join('  --'+c['name'].lower().replace(' ','-')+': '+c['hex']+';\n' for c in palette)+'}\n'
(assets/'tokens/palette.css').write_text(css)
manifest['tokens/palette.css']=hashlib.sha256(css.encode()).hexdigest()
(out/'collection.js').write_text('const library = '+json.dumps(dict(objects=objects,palette=palette),ensure_ascii=False,indent=2)+';\n')
(assets/'checksums.json').write_text(json.dumps(manifest,indent=2)+'\n')
with zipfile.ZipFile(out/'Otherworld-Design.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
    z.write(brand,'BRAND.md')
    for key in [*manifest,'checksums.json']:
        z.write(root/key if (root/key).is_file() else assets/key,'design/'+key)
print(len(objects),'objects,',len(manifest),'files in kit. Open',out/'index.html')
