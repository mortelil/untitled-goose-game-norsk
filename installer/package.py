"""Prepare offline payload and translation ZIP; optionally build native GUI."""
from pathlib import Path
import argparse,io,hashlib,json,shutil,zipfile
from fetch_inputs import fetch
ROOT=Path(__file__).resolve().parent
VERSION='0.3.1'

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
    from shared.build_gui import build as build_shared
    build_shared(ROOT, VERSION, 'untitled-goose-game-norsk', 'UntitledGooseGame-Norsk', prepare, ('LICENSE', 'README.md', 'bokmaal.json', 'sprakvalg/LESMEG.md'))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--build',action='store_true');args=parser.parse_args()
    build() if args.build else prepare()
