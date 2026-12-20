"""Gjenbruk v0.1.0-bygget i en midlertidig mappe, uten å endre kildene."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile
from hashlib import sha256
from installer import norsk, check

game = Path(sys.argv[1]).resolve()
os.chdir(Path(__file__).resolve().parent)
repo = Path("..")
managed = game/"Untitled_Data/Managed"
core = game/"BepInEx/core"
english = managed.parent/"StreamingAssets/StringTables/english.json"
digest = sha256((managed/"Assembly-CSharp.dll").read_bytes()).hexdigest()
check(digest=="e7aad4ecc9734838f0627424fc7e95dc35a8542b913a90fa58ecc4b758f4fc3b","Ukjent spillbygg")
out = Path("dist")
out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(dir=out) as tmp:
    work = Path(tmp).resolve()
    for name in ["bygg.py","patch.py","bokmaal.json","LICENSE","LESMEG.txt"]:
        shutil.copy(repo/name, work)
    shutil.copytree(repo/"LICENSES",work/"LICENSES")
    subprocess.run([sys.executable,"bygg.py",english],cwd=work,check=True)
    with zipfile.ZipFile(work/"dist/Gaas-nb.pyz") as old:
        data = json.loads(old.read("nb.json"))
    data["game"]=digest
    check(sha256(norsk(english.read_bytes(), data)).hexdigest()==data["bygg"],"Ulikt bygg")
    hashes=work/"Hashes.cs"
    hashes.write_text('static class Hashes {public const string Game="%s", English="%s", Norwegian="%s";}' %
                      (digest,data["original"],data["bygg"]))
    dll=work/"Bokmaal.dll"
    refs=[managed/(n+".dll") for n in ["mscorlib","System","System.Core","netstandard"]]
    refs.extend([core/"BepInEx.dll",core/"Mono.Cecil.dll"])
    compiler=sys.argv[2:] or ["mcs"]
    subprocess.run(compiler+["-nostdlib","-noconfig","-target:library"]+
                   ["-r:"+str(r) for r in refs]+["-out:"+str(dll),"Bokmaal.cs",hashes],check=True)
    with zipfile.ZipFile(work/"Sprakvalg.pyz","w",zipfile.ZIP_DEFLATED) as app:
        app.write("installer.py","__main__.py")
        app.write(dll,dll.name)
        app.writestr("nb.json",json.dumps(data,ensure_ascii=False))
    with zipfile.ZipFile(out/"untitled-goose-game-norsk-v0.2.0.zip","w",zipfile.ZIP_DEFLATED) as package:
        package.write(work/"Sprakvalg.pyz","Sprakvalg.pyz")
        package.write("LESMEG.md")
        for name in ["LICENSE","LICENSES/CC0-1.0.txt","LICENSES/MIT.txt"]:
            package.write(repo/name,name)
