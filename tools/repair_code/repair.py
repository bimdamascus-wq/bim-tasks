"""BIM Tasks code check / repair (2026-12-01: the owner edited and merged files on the server by hand).
check : compare every program file with the package's known-good copy (manifest.json). Read only.
repair: back up the current files, then put the known-good copy back. Never touches data/ (database, attachments,
        logo) or .env. Extra files found inside app/ are MOVED into the backup, not deleted.
Usage: python -I repair.py check|repair|undo <system root> <package folder> [backup folder]"""
import hashlib, json, re, shutil, sys, time
from pathlib import Path

TEXT = {'.py', '.html', '.css', '.js', '.json', '.txt', '.cmd', '.ps1', '.bat', '.vbs', '.sql', '.md', '.webmanifest', '.example', '.yml', '.pem'}
SKIP_EXTRA = ('__pycache__',)


def digest(p: Path):
    b = p.read_bytes()
    if p.suffix.lower() in TEXT:  # files copied by hand on Windows may have gained \r\n: not a real change
        b = b.replace(b'\r\n', b'\n').lstrip(b'\xef\xbb\xbf')
    return hashlib.sha256(b).hexdigest()


def scan(root: Path, man: dict):
    changed, missing = [], []
    for rel, h in man.items():
        p = root / rel
        if not p.is_file():
            missing.append(rel)
        elif digest(p) != h:
            changed.append(rel)
    known = set(man) | {'app/release.json'}
    extra = sorted(str(p.relative_to(root)).replace('\\', '/') for p in (root / 'app').rglob('*')
                   if p.is_file() and not any(s in p.parts for s in SKIP_EXTRA) and p.suffix != '.pyc'
                   and str(p.relative_to(root)).replace('\\', '/') not in known)
    return changed, missing, extra


def report(root: Path, man: dict, pkg: dict):
    changed, missing, extra = scan(root, man)
    rel = root / 'app' / 'release.json'
    cur = rel.read_text(encoding='utf-8', errors='replace').strip() if rel.is_file() else '(no release.json)'
    out = [f'BIM Tasks code check  {time.strftime("%Y-%m-%d %H:%M")}', f'system folder: {root}',
           f'installed release.json: {cur}', f'known-good copy in this tool: commit {pkg["commit"]}, {len(man)} files', '',
           f'[changed: {len(changed)}]'] + [f'  {x}' for x in changed] + [
           '', f'[missing: {len(missing)}]'] + [f'  {x}' for x in missing] + [
           '', f'[extra files inside app (not part of the system): {len(extra)}]'] + [f'  {x}' for x in extra]
    bk = root / '_safe_patch_backups'
    if bk.is_dir():
        dirs = sorted((d for d in bk.iterdir() if d.is_dir()), key=lambda d: d.stat().st_mtime)[-12:]
        out += ['', '[last update/repair backups]'] + [f'  {d.name}' for d in dirs]
    out += ['', 'RESULT: ' + ('all program files match - nothing to repair.' if not (changed or missing or extra)
                              else 'differences found - REPAIR_FILES.cmd puts the known-good copy back (data is not touched).')]
    return '\n'.join(out), changed, missing, extra


def main():
    mode, root, here = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    man = json.loads((here / 'manifest.json').read_text(encoding='utf-8'))
    pkg = man.pop('_package')
    if mode == 'check':
        text, changed, _, _ = report(root, man, pkg)
        print(text)
        # The exact changed lines (2026-12-01: the owner moved the folders and edited paths; these files hold no secrets).
        import difflib
        for rel in changed:
            if Path(rel).suffix.lower() not in TEXT:
                continue
            new = (root / rel).read_bytes().replace(b'\r\n', b'\n').lstrip(b'\xef\xbb\xbf').decode('utf-8', 'replace').splitlines()
            old = (here / 'payload' / rel).read_bytes().replace(b'\r\n', b'\n').lstrip(b'\xef\xbb\xbf').decode('utf-8', 'replace').splitlines()
            diff = [l for l in difflib.unified_diff(old, new, 'known-good', 'server', n=0, lineterm='') if not l.startswith('@@')][2:]
            diff = [l[:1] + '  (hidden: looks like a key or password)' if re.search(r'(?i)token|secret|passw|api[_-]?key|bot\d{6,}:', l) else l for l in diff]
            print(f'\n--- {rel}'); print('\n'.join(diff[:30]) + ('\n  ...' if len(diff) > 30 else ''))
        return 0
    if mode == 'undo':  # put back what repair saved (used automatically when the repaired system does not start)
        bk = Path(sys.argv[4])
        for p in (bk / 'files').rglob('*'):
            if p.is_file():
                dst = root / p.relative_to(bk / 'files'); dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(p, dst)
        for rel in json.loads((bk / 'new_files.json').read_text(encoding='utf-8')):
            (root / rel).unlink(missing_ok=True)
        print('undo done')
        return 0
    text, changed, missing, extra = report(root, man, pkg)
    print(text)
    bk = root / '_safe_patch_backups' / f'repair_{time.strftime("%Y%m%d_%H%M%S")}'
    (bk / 'files').mkdir(parents=True)
    (bk / 'report_before.txt').write_text(text, encoding='utf-8')
    for rel in changed + extra + ['app/release.json']:
        src = root / rel
        if src.is_file():
            dst = bk / 'files' / rel; dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, dst)
    (bk / 'new_files.json').write_text(json.dumps(missing), encoding='utf-8')
    for rel in changed + missing:
        dst = root / rel; dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(here / 'payload' / rel, dst)
    for rel in extra:
        (root / rel).unlink()
    (root / 'app' / 'release.json').write_text(json.dumps({'commit': pkg['commit'], 'name': 'repair_code'}), encoding='utf-8')
    left = scan(root, man)
    print(f'\nBACKUP={bk}')
    print('REPAIRED: ' + ('all files match now.' if not any(left) else f'still different: {left}'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
