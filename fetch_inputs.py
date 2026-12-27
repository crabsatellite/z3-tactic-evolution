"""Download only the 78 hash-locked input files from the public GitHub snapshot."""
from pathlib import Path
import hashlib,io,json,urllib.request,zipfile

rev = '6b5bd82ca2fe68044d853450c9a2722f3237b2b5'
src = 'https://codeload.github.com/crabsatellite/z3-tactic-evolution/zip/' + rev
root = Path(__file__).resolve().parent
files = json.loads((root/'inputs.json').read_bytes())
assert len(files)==78
with urllib.request.urlopen(src, timeout=90) as response:
    raw = response.read()
with zipfile.ZipFile(io.BytesIO(raw)) as zf:
    for name, expected in files.items():
        p = root/'data'/name
        if not p.resolve().is_relative_to(root/'data'):
            raise ValueError(name)
        b = zf.read('z3-tactic-evolution-'+rev+'/data/'+name)
        if hashlib.sha256(b).hexdigest()!=expected:
            raise ValueError('Snapshot mismatch: '+name)
        if p.exists():
            if p.read_bytes()!=b:
                raise FileExistsError('Local data differs. Extract the archive in an empty location.')
        else:
            p.parent.mkdir(exist_ok=True,parents=True)
            with p.open('xb') as f:
                f.write(b)
print('78 input files verified')
