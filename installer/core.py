"""Shared, UI-independent offline installer. Game-specific values live in game.json."""
from pathlib import Path
import hashlib
import json
import os
import re
import tempfile
import shutil
import psutil

class InstallError(Exception):
    pass

def digest(data):
    return hashlib.sha256(data).hexdigest()

def read_json(path):
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (ValueError, OSError) as e:
        raise InstallError(f'Kan ikke lese {path.name}: {e}') from e

def safe_path(root, relative):
    parts = relative.split('/')
    if not parts or any(p in ('', '.', '..') or ':' in p or '\\' in p for p in parts):
        raise InstallError('Ugyldig filsti i pakken.')
    current = root
    for part in parts:
        current = current / part
        if current.is_symlink() or current.is_junction():
            raise InstallError(f'Kan ikke endre symbolske lenker: {relative}')
    return current

def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        temp = Path(f.name)
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    try:
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)

def game_running(executable):
    wanted = executable.casefold()
    for process in psutil.process_iter(['name', 'cmdline']):
        try:
            name = process.info.get('name') or ''
            args = process.info.get('cmdline') or []
            if name.casefold() == wanted or any(a.replace('\\', '/').split('/')[-1].casefold() == wanted for a in args):
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return False

def discover_games(game, roots=None):
    if roots is None:
        home = Path.home()
        roots = [home/'.steam/steam', home/'.local/share/Steam', home/'.var/app/com.valvesoftware.Steam/.local/share/Steam']
        if os.name == 'nt':
            import winreg
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam') as key:
                    roots.append(Path(winreg.QueryValueEx(key, 'SteamPath')[0]))
            except OSError:
                pass
            roots += [Path(os.environ.get('PROGRAMFILES(X86)', 'C:/Program Files (x86)'))/'Steam']
    libraries = set()
    for root in roots:
        libraries.add(root.resolve())
        try:
            content = (root/'steamapps/libraryfolders.vdf').read_text(encoding='utf-8')
            for path in re.findall(r'"path"\s+"((?:\\.|[^"\\])*)"', content):
                libraries.add(Path(path.replace('\\\\', '\\')).resolve())
        except OSError:
            pass
    found = set()
    for library in libraries:
        steamapps = library/'steamapps'
        names = [game['steam_folder']]
        try:
            content = (steamapps/f'appmanifest_{game["steam_id"]}.acf').read_text(encoding='utf-8')
            match = re.search(r'"installdir"\s+"([^"\\/]+)"', content)
            if match:
                names.append(match[1])
        except OSError:
            pass
        for name in names:
            path = steamapps/'common'/name
            if (path/game['executable']).is_file():
                found.add(path.resolve())
    return sorted(found)

class Installer:
    def __init__(self, bundle, running=game_running):
        self.bundle = Path(bundle)
        self.game = read_json(self.bundle/'game.json')
        self.running = running
        self.state_name = f'.spill-pa-norsk/{self.game["id"]}.json'
        self.lock_name = '.spill-pa-norsk/install.lock'

    def payload(self, root=None):
        files = {}
        for name, expected in self.game['files'].items():
            if 'generate' in expected:
                spec = expected['generate']
                if root is None or spec['type'] != 'json-items-overlay':
                    raise InstallError('Ukjent språkfilformat.')
                original = safe_path(root, spec['source']).read_bytes()
                if digest(original) != self.game['game_checks'].get(spec['source']):
                    raise InstallError('Original språkfil har feil versjon. Ingen filer er endret.')
                patch_data = safe_path(self.bundle, spec['patch']).read_bytes()
                if digest(patch_data) != spec['patch_sha256']:
                    raise InstallError('Installasjonspakken er skadet. Last den ned på nytt.')
                table = json.loads(original)
                for index, value in json.loads(patch_data)['endringer']:
                    if value and value.strip():
                        table['items'][index]['value'] = value
                data = json.dumps(table, ensure_ascii=False, indent=2).encode('utf-8')
            else:
                data = safe_path(self.bundle/'payload', name).read_bytes()
            if digest(data) != expected['sha256']:
                raise InstallError('Installasjonspakken er skadet. Last den ned på nytt.')
            files[name] = data
        return files

    def folder(self, folder, verify_game=True):
        root = Path(folder).resolve()
        if not root.is_dir() or not safe_path(root, self.game['executable']).is_file():
            raise InstallError('Velg spillmappa med ' + self.game['executable'] + '. På Linux må Windows-utgaven være installert via Proton.')
        if self.running(self.game['executable']):
            raise InstallError('Lukk spillet før du fortsetter.')
        if safe_path(root, self.lock_name).exists():
            raise InstallError('En installasjon pågår eller ble avbrutt. Behold mappa .spill-pa-norsk og kontakt oss før du prøver igjen.')
        if verify_game:
            for name, expected in self.game['game_checks'].items():
                path = safe_path(root, name)
                if not path.is_file() or digest(path.read_bytes()) != expected:
                    raise InstallError(f'Spillfilene stemmer ikke med støttet bygg {self.game["build"]}. Ingen filer er endret.')
        return root

    def state(self, root):
        path = safe_path(root, self.state_name)
        if not path.exists():
            return None
        state = read_json(path)
        allowed = {p for p, meta in self.game['files'].items() if meta['kind'] == 'translation'}
        if state.get('schema') != 1 or state.get('game') != self.game['id'] or not isinstance(state.get('owned'), dict) or not set(state['owned']) <= allowed:
            raise InstallError('Ukjent installasjonskvittering. Ingen filer er endret.')
        for name, expected in state['owned'].items():
            p = safe_path(root, name)
            if not p.is_file() or digest(p.read_bytes()) != expected:
                raise InstallError(f'{name} er endret eller mangler. Ta vare på egne endringer før du fortsetter.')
        return state

    def plan(self, folder):
        root = self.folder(folder)
        data = self.payload(root)
        state = self.state(root)
        # Unknown injectors/older manual patches must not be silently overwritten.
        for name in self.game.get('conflicts', []):
            if safe_path(root, name).exists():
                raise InstallError(f'Fant en annen modlaster eller gammel patch: {name}. Denne må avklares først.')
        loader = [p for p, m in self.game['files'].items() if m['kind'] == 'loader']
        has_loader = (root/'BepInEx/core').exists() or (root/'winhttp.dll').exists() or (root/'doorstop_config.ini').exists()
        if has_loader:
            for name in loader:
                p = safe_path(root, name)
                if not p.is_file() or p.read_bytes() != data[name]:
                    raise InstallError('Eksisterende BepInEx-oppsett avviker fra den testede versjonen. Det blir ikke overskrevet. Bruk pakken med kun oversettelsen hvis oppsettet ditt er kompatibelt.')
        writes = {}
        for name, content in data.items():
            path = safe_path(root, name)
            if path.exists():
                if not path.is_file():
                    raise InstallError(f'En mappe blokkerer {name}.')
                if path.read_bytes() == content:
                    continue
                if not state or name not in state['owned']:
                    raise InstallError(f'En eksisterende fil vil bli overskrevet: {name}. Ingen filer er endret.')
            writes[name] = content
        return root, state, writes, has_loader

    def install(self, folder):
        root, state, writes, has_loader = self.plan(folder)
        owned = {p: m['sha256'] for p, m in self.game['files'].items() if m['kind'] == 'translation'}
        receipt = {'schema': 1, 'game': self.game['id'], 'version': self.game['version'], 'owned': owned}
        writes[self.state_name] = (json.dumps(receipt, indent=2)+'\n').encode()
        self.transaction(root, writes)
        return 'Norsk er installert. ' + self.game['language_help']

    def uninstall(self, folder):
        # Allow removing our translation after the game itself has updated.
        root = self.folder(folder, verify_game=False)
        state = self.state(root)
        if not state:
            raise InstallError('Fant ingen installasjon laget av dette programmet.')
        self.transaction(root, {**{p: None for p in state['owned']}, self.state_name: None})
        return 'Norsk er fjernet. BepInEx, andre modder og lagrede spill er beholdt.'

    def transaction(self, root, writes):
        paths = {name: safe_path(root, name) for name in writes}
        previous = {name: path.read_bytes() if path.exists() else None for name, path in paths.items()}
        lock = safe_path(root, self.lock_name)
        lock.parent.mkdir(parents=True, exist_ok=True)
        try:
            with lock.open('x') as f:
                f.write('Installasjon pågår. Ikke fjern denne fila under installasjon.\n')
        except FileExistsError as e:
            raise InstallError('En annen installasjon pågår.') from e
        # Keep recovery copies on disk if the process is interrupted.
        recovery = Path(tempfile.mkdtemp(prefix='recovery-', dir=lock.parent))
        try:
            (recovery/'journal.json').write_text(json.dumps({n: v is not None for n,v in previous.items()}), encoding='utf-8')
            for name, old in previous.items():
                if old is not None:
                    atomic_write(safe_path(recovery, name), old)
            completed = []
            try:
                for name, content in writes.items():
                    completed.append(name)
                    if content is None:
                        paths[name].unlink()
                    else:
                        atomic_write(paths[name], content)
            except Exception:
                for name in reversed(completed):
                    if previous[name] is None:
                        paths[name].unlink(missing_ok=True)
                    else:
                        atomic_write(paths[name], previous[name])
                raise
        except Exception:
            # Recovery metadata retained if rollback itself fails.
            if all((p.read_bytes() if p.is_file() else None) == previous[n] for n,p in paths.items()):
                shutil.rmtree(recovery)
                lock.unlink()
            raise
        else:
            shutil.rmtree(recovery)
            lock.unlink()
