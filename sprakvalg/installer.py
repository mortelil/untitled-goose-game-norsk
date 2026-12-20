"""Installerer to nye filer. Overskriver aldri en spillfil."""
import argparse
import json
from hashlib import sha256
from pathlib import Path
import zipfile


def norsk(raw, data):
    game = json.loads(raw)
    for index, value in data["endringer"]:
        if value and value.strip():
            game["items"][index]["value"] = value
    return json.dumps(game, ensure_ascii=False, indent=2).encode()


def check(ok, message):
    if not ok:
        raise SystemExit(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("handling", choices=["installer", "avinstaller"])
    parser.add_argument("spillmappe", type=Path)
    args = parser.parse_args()
    root = args.spillmappe.resolve()
    base = root / "Untitled_Data"
    tables = base / "StreamingAssets/StringTables"
    patchers = root / "BepInEx/patchers"
    dll = patchers / "Bokmaal.dll"
    nb = tables / "norwegian.json"
    for path in [dll, nb]:
        check(not path.is_symlink() and root in path.resolve().parents, "Uventet lenke i spillmappa.")
    with zipfile.ZipFile(Path(__file__).parent) as z:
        data = json.loads(z.read("nb.json"))
        code = z.read("Bokmaal.dll")
    if args.handling == "avinstaller":
        for path, digest in [(dll, sha256(code).hexdigest()), (nb, data["bygg"])]:
            if path.exists():
                check(sha256(path.read_bytes()).hexdigest() == digest,
                      "Ukjent fil, stopper før sletting av " + str(path))
        dll.unlink(missing_ok=True)
        nb.unlink(missing_ok=True)
        print("Språktillegget er fjernet. BepInEx og originalfilene er beholdt.")
        return
    check((patchers.parent/"core/BepInEx.dll").is_file() and patchers.is_dir(),
          "Installer BepInEx 5 x64 og start spillet én gang først.")
    assembly = base/"Managed/Assembly-CSharp.dll"
    check(assembly.is_file() and sha256(assembly.read_bytes()).hexdigest()==data["game"],
          "Feil spillmappe eller spillversjon.")
    raw = (tables/"english.json").read_bytes()
    check(sha256(raw).hexdigest()==data["original"],
          "Ukjent english.json. Tillegget krever originalfila fra Steam-bygg 6172342.")
    result = norsk(raw, data)
    check(sha256(result).hexdigest()==data["bygg"], "Norsk fil avviker fra bygget.")
    check(not dll.exists() and not nb.exists(), "Filer finnes allerede. Ingenting overskrives.")
    created = []
    try:
        for path, content in [(nb, result), (dll, code)]:
            with path.open("xb") as f:
                created.append(path)
                f.write(content)
            check(path.read_bytes()==content, "Feil ved gjenlesing.")
    except BaseException:
        for path in reversed(created):
            path.unlink(missing_ok=True)
        raise
    print("Installert. Velg Norsk bokmål i spillets språkmeny.")


if __name__ == "__main__":
    main()
