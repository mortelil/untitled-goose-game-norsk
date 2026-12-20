"""Kjør med stien til en ren spillkopi. Tester bare i midlertidig mappe."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile
import re
from installer import norsk

game=Path(sys.argv[1]).resolve()
os.chdir(Path(__file__).resolve().parent)
def markers(s):
    return re.findall(r'<[^>\n]+>|[<>\[\]]|~+|\n|\{[^}]*\}|%[0-9$]*[dsif]|•',s)

with tempfile.TemporaryDirectory(dir="dist") as directory:
    root=Path(directory).resolve()
    with zipfile.ZipFile("dist/untitled-goose-game-norsk-v0.2.1.zip") as z:
        assert z.testzip() is None
        assert set(z.namelist())=={"LESMEG.md","LICENSE","LICENSES/MIT.txt","LICENSES/CC0-1.0.txt","Sprakvalg.pyz"}
        z.extractall(root)
    app=root/"Sprakvalg.pyz"
    with zipfile.ZipFile(app) as z:
        assert set(z.namelist())=={"__main__.py","Bokmaal.dll","nb.json"}
        data=json.loads(z.read("nb.json"))
        assert z.read("__main__.py")==Path("installer.py").read_bytes()
    for name in ["Untitled_Data/Managed/Assembly-CSharp.dll",
                 "Untitled_Data/StreamingAssets/StringTables/english.json","BepInEx/core/BepInEx.dll"]:
        target=root/name
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy(game/name,target)
    english=root/"Untitled_Data/StreamingAssets/StringTables/english.json"
    raw=english.read_bytes()
    nb=english.with_name("norwegian.json")
    dll=root/"BepInEx/patchers/Bokmaal.dll"
    dll.parent.mkdir()
    def run(action,ok=True):
        p=subprocess.run([sys.executable,app,action,root],capture_output=True)
        assert (p.returncode==0)==ok,p.stderr
    english.write_bytes(b"wrong")
    run("installer",False)
    assert not nb.exists() and not dll.exists()
    english.write_bytes(raw)
    run("installer")
    run("installer",False)
    src=json.loads(Path("../bokmaal.json").read_bytes())
    rows=json.loads(raw)["items"]
    result=json.loads(nb.read_bytes())["items"]
    assert len(rows)==len(result)==len(src)==332
    assert len(set(r["key"] for r in result))==332
    assert len(set(i for i,v in data["endringer"]))==len(data["endringer"])==315
    for a,b in zip(rows,result):
        assert b==dict(a,value=src[a["key"]] or a["value"])
        assert markers(a["value"])==markers(b["value"])
    assert set("æøå")<=set(nb.read_text(encoding="utf8"))
    i=next(i for i,r in enumerate(rows) if r["key"]=="TITLE_BEGIN")
    missing=dict(data,endringer=[p for p in data["endringer"] if p[0]!=i])
    assert json.loads(norsk(raw,missing))["items"][i]["value"]=="Begin"
    good=nb.read_bytes()
    nb.write_bytes(b"other")
    run("avinstaller",False)
    assert dll.exists() and nb.read_bytes()==b"other"
    nb.write_bytes(good)
    run("avinstaller")
    assert not nb.exists() and not dll.exists() and english.read_bytes()==raw
    print("OK: 332 ID-er, 315 endringer, tegn, markører, reservetekst, versjon og avinstallasjon.")
