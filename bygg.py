"""Bygg og prøv patchen med en lokal, uendret språkfil."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

def sha(data):
    return hashlib.sha256(data).hexdigest()

def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplisert nøkkel")
    return obj

def markers(s):
    return re.findall(r'<[^>\n]+>|[<>\[\]]|~+|\n|\{[^}]*\}|%[0-9$]*[dsif]|•', s)

raw = Path(sys.argv[1]).read_bytes()
if sha(raw) != 'f398bb15c3557e506b111346bbea64c04eadf6a22ae9dc8ac685b890c1f8f77d':
    sys.exit("Feil originalversjon")
game = json.loads(raw)
nb = json.loads(Path('bokmaal.json').read_text(encoding='utf8'), object_pairs_hook=unique)
changes = []
for i, row in enumerate(game['items']):
    key, old = row['key'], row['value']
    new = nb.pop(key)
    if new is None:
        continue
    limit = 12 if key.startswith('ACTION_') else 16 if key.startswith(
        ('LANGUAGE_', 'SETTING_QUALITY')) or key in {
        'SETTING_BEND_TOGGLE','SETTING_RUN_TOGGLE','SETTING_WINGS_TOGGLE',
        'SETTING_ZOOM_TOGGLE'} else {
        'SETTING_LEGIBLETEXT':22,'SETTING_SCREEN1':14,'SETTING_SCREEN2':14,
        'SETTING_SCREEN3':14,'SETTING_GOOSEANDPEOPLE':18,'SETTING_GOOSEONLY':18
    }.get(key, 10000)
    if (not isinstance(new,str) or not new.strip() or not old or new == old
            or '\0' in new or len(new)>limit or markers(old)!=markers(new)):
        sys.exit('Kontroller '+key)
    changes.append((i,new))
    row['value'] = new
if nb or len(game['items'])!=332 or not set('æøå') <= set(str(changes)):
    sys.exit('Kontroller ID-er og norske tegn')
built = json.dumps(game,ensure_ascii=False,indent=2).encode()
out = Path('dist')
out.mkdir(exist_ok=True)
patch = out/'Gaas-nb.pyz'
def add(z,name,data):
    z.writestr(zipfile.ZipInfo(name),data,compress_type=zipfile.ZIP_DEFLATED)

with zipfile.ZipFile(patch,'w') as z:
    add(z,'__main__.py',Path('patch.py').read_bytes())
    add(z,'nb.json',json.dumps(dict(original=sha(raw),bygg=sha(built),endringer=changes),ensure_ascii=False))
with tempfile.TemporaryDirectory(dir=out) as tmp:
    target = Path(tmp)/'english.json'
    target.write_bytes(raw)
    for action,expected in [('installer',built),('avinstaller',raw)]:
        subprocess.run([sys.executable,patch,action,target],check=True)
        if target.read_bytes()!=expected:
            sys.exit('Avvik etter '+action)
archive = out/'untitled-goose-game-norsk-v0.1.0.zip'
with zipfile.ZipFile(archive,'w') as z:
    add(z,patch.name,patch.read_bytes())
    for name in ['LESMEG.txt','LICENSE','LICENSES/MIT.txt','LICENSES/CC0-1.0.txt']:
        add(z,name,Path(name).read_bytes())
(out/'SHA256SUMS.txt').write_bytes((sha(archive.read_bytes())+'  '+archive.name+'\n').encode())
print(len(changes),'endringer. Norsk fil',sha(built))
