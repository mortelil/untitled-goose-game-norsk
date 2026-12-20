"""Reversibel filpatch for én bestemt versjon av english.json."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import zipfile

def digest(data):
    return hashlib.sha256(data).hexdigest()

def replace(path, data, expected):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
            tmp.chmod(path.stat().st_mode & 0o777)
            if path.read_bytes() != expected:
                raise SystemExit('Fila ble endret underveis.')
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('handling', choices=['installer', 'avinstaller'])
    parser.add_argument('fil', type=Path, help='sti til english.json')
    args = parser.parse_args()
    path = args.fil
    backup = path.with_suffix('.json.nb-bak')
    if path.name != 'english.json' or path.is_symlink() or not path.is_file() or backup.is_symlink():
        parser.error('Velg en vanlig english.json uten symbolske lenker.')
    with zipfile.ZipFile(Path(__file__).parent) as package:
        data = json.loads(package.read('nb.json'))
    current = path.read_bytes()
    if args.handling == 'installer':
        if digest(current) != data['original']:
            parser.error('Ukjent versjon eller allerede endret fil.')
        game = json.loads(current)
        for index, value in data['endringer']:
            game['items'][index]['value'] = value
        result = json.dumps(game, ensure_ascii=False, indent=2).encode()
        if digest(result) != data['bygg']:
            parser.error('Bygget avviker fra kontrollsummen.')
        if not backup.exists():
            with backup.open('xb') as stream:
                stream.write(current)
                stream.flush()
                os.fsync(stream.fileno())
        if not backup.is_file() or backup.read_bytes() != current:
            parser.error('Avvikende sikkerhetskopi. Ingen overskriving.')
    else:
        if digest(current) != data['bygg'] or not backup.is_file():
            parser.error('Ukjent bygg eller manglende sikkerhetskopi.')
        result = backup.read_bytes()
        if digest(result) != data['original']:
            parser.error('Ugyldig sikkerhetskopi.')
    replace(path, result, current)
    if path.read_bytes() != result:
        raise SystemExit('Feil ved gjenlesing.')
    print('Norsk installert.' if args.handling == 'installer' else 'Original gjenopprettet.')
    print('Sikkerhetskopi:', backup)

if __name__ == '__main__':
    main()
