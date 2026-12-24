"""Check that the exported kit and the browser's copies match every digest."""
import hashlib, json, struct, sys, zipfile
from pathlib import Path
out=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[2]/'dist/design'
assets=out/'assets'
checks=json.loads((assets/'checksums.json').read_text())
with zipfile.ZipFile(out/'Otherworld-Design.zip') as z:
    assert z.testzip() is None
    assert set(z.namelist())=={'BRAND.md',*('design/'+key for key in [*checks,'checksums.json'])}
    for name,digest in checks.items():
        b=z.read('design/'+name)
        assert hashlib.sha256(b).hexdigest()==digest,name
        if not name.startswith('gallery/'): assert (assets/name).read_bytes()==b,name
glb=(assets/'objects/computer/computer.glb').read_bytes()
assert struct.unpack_from('<4sII',glb)==(b'glTF',2,len(glb))
doc=json.loads(glb[20:20+struct.unpack_from('<I',glb,12)[0]])
assert doc['meshes'] and not any('uri' in item for item in doc['buffers'])
print(len(checks),'kit checksums passed. Embedded GLB checked.')
