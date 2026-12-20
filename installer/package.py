"""Prepare offline payload and translation ZIP; optionally build native GUI."""
from pathlib import Path
import argparse,io,hashlib,json,shutil,subprocess,sys,zipfile,importlib.metadata,tarfile
from fetch_inputs import fetch
ROOT=Path(__file__).resolve().parent
VERSION='0.3.0'

def gui_notices(app, out):
    entries = fetch('gui-sources.lock.json')
    for item in entries:
        archive = ROOT/'inputs'/item['name']
        with tarfile.open(archive, 'r:gz') as tar:
            for member in tar.getmembers():
                parts = Path(member.name).parts
                if not member.isfile() or '..' in parts or Path(member.name).is_absolute():
                    continue
                leaf = parts[-1].lower()
                if any(word in leaf for word in ('license', 'copying', 'copyright')) or 'LICENSES' in parts:
                    if member.size > 2_000_000: continue
                    target = app/'licenses/Qt-sources'/member.name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(tar.extractfile(member).read())
    sourcekit = out/f'untitled-goose-game-norsk-v{VERSION}-gui-kilder.zip'
    with zipfile.ZipFile(sourcekit, 'w', zipfile.ZIP_DEFLATED) as z:
        for item in entries:
            z.write(ROOT/'inputs'/item['name'], item['name'], compress_type=zipfile.ZIP_STORED)
        z.write(ROOT/'gui-sources.lock.json', 'gui-sources.lock.json')
        for p in sorted(ROOT.glob('*')):
            if p.suffix in ('.py', '.json', '.md', '.txt'):
                z.write(p, 'installer/'+p.name)
    (app/'licenses/Qt-INFO.txt').write_text(
        'Qt/PySide6 6.10.1 er inkludert som separate dynamiske biblioteker under LGPL-3.0. '
        'Lisensene ligger i Qt-sources/. Tilsvarende kildekode og byggeskript leveres ved siden av '
        'programnedlastingen i '+sourcekit.name+'. Bibliotekene kan erstattes i _internal/ '
        '(på Linux også under PySide6/Qt/lib). Det er tillatt å modifisere og undersøke programmet '
        'for å feilsøke egne endringer i disse bibliotekene. Se kildearkivenes README og byggedokumentasjon.\n',
        encoding='utf-8')
    shutil.copyfile(ROOT/'LICENSE.txt', app/'licenses/Installer-MIT.txt')

def sha(data):return hashlib.sha256(data).hexdigest()
def prepare():
    entries=fetch();bundle=ROOT/'bundle'
    if bundle.exists():shutil.rmtree(bundle)
    payload=bundle/'payload';payload.mkdir(parents=True)
    manifest={'schema':1,'id':'untitled-goose-game','title':'Untitled Goose Game','version':VERSION,'build':'6172342','steam_id':'837470','steam_folder':'Untitled Goose Game','executable':'Untitled.exe','language_help':'Start spillet via Steam og velg Options → Language → Norsk bokmål (sist, etter nederlandsk).','conflicts':['version.dll','dinput8.dll','dxgi.dll'],'files':{}}
    with zipfile.ZipFile(ROOT/'inputs/bepinex.zip') as z:
        assert z.testzip() is None
        for name in z.namelist():
            if name.endswith('/') or not (name.startswith('BepInEx/core/') or name in ('.doorstop_version','doorstop_config.ini','winhttp.dll')):continue
            assert '..' not in Path(name).parts and not Path(name).is_absolute()
            data=z.read(name);target=payload/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
            manifest['files'][name]={'sha256':sha(data),'kind':'loader'}
    with zipfile.ZipFile(ROOT/'inputs/translation.zip') as z:
        manual=z.read('Sprakvalg.pyz')
    with zipfile.ZipFile(io.BytesIO(manual)) as z:
        code=z.read('Bokmaal.dll');patch_data=z.read('nb.json')
    patch=json.loads(patch_data)
    translations=json.loads((ROOT.parent/'bokmaal.json').read_text(encoding='utf-8'))
    assert len(translations)==332 and len(patch['endringer'])==315
    assert len({i for i,v in patch['endringer']})==315
    assert sorted(v for i,v in patch['endringer'])==sorted(v for v in translations.values() if v is not None)
    name='BepInEx/patchers/Bokmaal.dll'
    target=payload/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(code)
    manifest['files'][name]={'sha256':sha(code),'kind':'translation'}
    source='Untitled_Data/StreamingAssets/StringTables/english.json'
    manifest['game_checks']={'Untitled_Data/Managed/Assembly-CSharp.dll':patch['game'],source:patch['original']}
    (bundle/'translation.json').write_bytes(patch_data)
    manifest['files']['Untitled_Data/StreamingAssets/StringTables/norwegian.json']={'sha256':patch['bygg'],'kind':'translation','generate':{'type':'json-items-overlay','source':source,'patch':'translation.json','patch_sha256':sha(patch_data)}}
    (bundle/'game.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    for folder in ('licenses','sources'):(bundle/folder).mkdir()
    for item in entries:
        if item['name'].endswith('.txt'):shutil.copyfile(ROOT/'inputs'/item['name'],bundle/'licenses'/item['name'])
        if item['name'].endswith('-source.zip'):shutil.copyfile(ROOT/'inputs'/item['name'],bundle/'sources'/item['name'])
    shutil.copyfile(ROOT.parent/'LICENSE',bundle/'licenses/Translation.txt')
    (bundle/'THIRD-PARTY-NOTICES.txt').write_text('BepInEx 5.4.23.6 og biblioteker: se licenses/. UnityDoorstop 4.6.0: LGPL-2.1, komplett oppstrøms kildearkiv i sources/.\nDisse komponentene beholder sine egne lisenser og er ikke underlagt oversettelsens distribusjonsvilkår.\n\n'+json.dumps(entries,indent=2)+'\n',encoding='utf-8')
    out=ROOT.parent/'dist';out.mkdir(exist_ok=True)
    with zipfile.ZipFile(out/f'untitled-goose-game-norsk-v{VERSION}-kun-oversettelsen.zip','w',zipfile.ZIP_DEFLATED) as z:
        z.writestr(zipfile.ZipInfo('Sprakvalg.pyz'),manual,compress_type=zipfile.ZIP_DEFLATED)
        z.writestr(zipfile.ZipInfo('LESMEG.md'),(ROOT.parent/'sprakvalg/LESMEG.md').read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
        z.writestr(zipfile.ZipInfo('LICENSE'),(ROOT.parent/'LICENSE').read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
    print('Kontrollert 315 oversettelser for 332 tekstfelt. Offline-pakke og oversettelses-ZIP klare.')
    return bundle,out

def build():
    bundle,out=prepare()
    spec = ROOT/'Spill-pa-norsk.spec'
    spec.write_text(f"""a = Analysis([{str(ROOT/'app.py')!r}], pathex=[{str(ROOT)!r}], binaries=[], datas=[({str(bundle)!r}, 'bundle')], hiddenimports=[], excludes=['PySide6.QtQml', 'PySide6.QtQuick', 'PySide6.QtPdf', 'PySide6.QtVirtualKeyboard'])
# Widgets-only UI: discard optional plugins that pull in unrelated Qt modules.
blocked = ('qt6qml', 'qt6quick', 'qt6virtualkeyboard', 'qt6pdf', 'qvirtualkeyboard', 'qpdf')
a.binaries = [entry for entry in a.binaries if not any(x in entry[0].lower() for x in blocked)]
a.datas = [entry for entry in a.datas if not any(x in entry[0].lower() for x in blocked)]
# Use host desktop libraries on Linux; do not redistribute arbitrary distro libraries.
import sys
if sys.platform.startswith('linux'):
    a.binaries = [e for e in a.binaries if not e[1].startswith(('/lib/', '/usr/lib/')) or 'libpython' in e[0] or e[2] == 'EXTENSION']
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='Spill-pa-norsk', debug=False, strip=False, upx=False, console=False)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='UntitledGooseGame-Norsk')
""", encoding='utf-8')
    subprocess.run([sys.executable,'-m','PyInstaller','--noconfirm','--clean','--distpath',str(ROOT/'native'),'--workpath',str(ROOT/'build'),str(spec)],check=True)
    app=ROOT/'native/UntitledGooseGame-Norsk'
    # Distribution/source material outside the executable for easy access and replacement.
    shutil.copytree(bundle/'licenses',app/'licenses',dirs_exist_ok=True)
    shutil.copytree(bundle/'sources',app/'sources',dirs_exist_ok=True)
    shutil.copyfile(bundle/'THIRD-PARTY-NOTICES.txt',app/'THIRD-PARTY-NOTICES.txt')
    shutil.copyfile(ROOT/'BRUK.md',app/'LES-MEG.md')
    # Include Python/Qt/runtime notices supplied by their wheels.
    for package in ('PySide6','PySide6_Essentials','shiboken6','psutil','pyinstaller'):
        dist=importlib.metadata.distribution(package)
        for f in dist.files or []:
            if any('license' in part.lower() or 'copying' in part.lower() for part in f.parts) and dist.locate_file(f).is_file():
                target=app/'licenses'/package/str(f).replace('../','')
                target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(dist.locate_file(f),target)
    import sysconfig
    license=Path(sysconfig.get_path('stdlib'))/'LICENSE.txt'
    if license.exists():shutil.copyfile(license,app/'licenses/Python.txt')
    gui_notices(app, out)
    for required in ('Python-3.12-LICENSE.txt','OpenSSL-3.0-LICENSE.txt','OpenSSL-3.5-LICENSE.txt','BepInEx-MIT.txt','Doorstop-LGPL-2.1.txt','Installer-MIT.txt','Qt-INFO.txt'):
        assert (app/'licenses'/required).is_file(), 'Mangler lisens: '+required
    platform='windows-x64' if sys.platform=='win32' else 'linux-x64'
    ext='zip' if sys.platform=='win32' else 'gztar'
    shutil.make_archive(str(out/f'untitled-goose-game-norsk-v{VERSION}-{platform}'),ext,root_dir=app.parent,base_dir=app.name)
    files=sorted(p for p in out.iterdir() if p.suffix in ('.zip','.gz'))
    (out/'SHA256SUMS.txt').write_text(''.join(f'{sha(p.read_bytes())}  {p.name}\n' for p in files),encoding='utf-8')
    print('Ferdig:',platform)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--build',action='store_true');args=parser.parse_args()
    build() if args.build else prepare()
