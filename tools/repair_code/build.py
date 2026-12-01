"""Build dist/BIM_Repair.zip: CHECK_FILES.cmd / REPAIR_FILES.cmd + the known-good program files of HEAD.
Scope = what the update packages install: app/, full_sync/, tools/ (except this folder), root launchers and scripts.
Never data/, .env, logs, backups."""
import hashlib, json, subprocess, sys, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from repair import TEXT  # same normalisation on both sides

REPO = Path(__file__).resolve().parents[2]
ROOT_EXT = ('.cmd', '.ps1', '.bat', '.vbs', '.py', '.sql', '.txt', '.pem')


def git(*a):
    return subprocess.run(['git', *a], cwd=REPO, check=True, capture_output=True).stdout


def in_scope(p):
    if p.startswith('tools/repair_code/'):
        return False
    if p.startswith(('app/', 'full_sync/', 'tools/')):
        return True
    return '/' not in p and p.endswith(ROOT_EXT) and p not in ('QA_REPORT.txt',)


files = [p for p in git('ls-files').decode().splitlines() if in_scope(p)]
commit = git('rev-parse', '--short', 'HEAD').decode().strip()
man = {'_package': {'commit': commit}}
out = REPO / 'dist' / 'BIM_Repair.zip'
out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for p in files:
        b = git('show', f'HEAD:{p}')
        n = b.replace(b'\r\n', b'\n').lstrip(b'\xef\xbb\xbf') if Path(p).suffix.lower() in TEXT else b
        man[p] = hashlib.sha256(n).hexdigest()
        z.writestr(f'BIM_Repair/payload/{p}', b)
    z.writestr('BIM_Repair/manifest.json', json.dumps(man, ensure_ascii=False, indent=0))
    for f in ('repair.py', 'repair.ps1', 'CHECK_FILES.cmd', 'create_lan_task.ps1', 'CREATE_LAN_TASK.cmd'):  # REPAIR_FILES.cmd withdrawn 2026-12-01: it would put the OLD paths back
        z.write(Path(__file__).parent / f, f'BIM_Repair/{f}')
print(out, len(files), 'files, commit', commit)
