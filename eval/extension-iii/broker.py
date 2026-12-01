"""Subject capabilities: fixture file reads/writes and named, networkless checks only."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check(work, script):
    # No host home, credentials, evidence, other trials, or writable fixture mount.
    cmd = ['bwrap', '--die-with-parent', '--unshare-all', '--new-session', '--clearenv',
           '--ro-bind', '/usr', '/usr', '--symlink', 'usr/bin', '/bin', '--symlink', 'usr/lib', '/lib',
           '--symlink', 'usr/lib64', '/lib64', '--dev', '/dev', '--tmpfs', '/tmp',
           '--ro-bind', str(work), '/work', '--chdir', '/work', '--setenv', 'PATH', '/usr/bin:/bin',
           '--setenv', 'HOME', '/tmp', '--', '/usr/bin/prlimit', '--as=268435456', '--cpu=3',
           '--nproc=24', '--fsize=1048576', '--nofile=64', '--', '/usr/bin/python3', '-IB', '-c',
           "import sys; sys.path.insert(0, '/work')\n" + script]
    try:
        p = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=5, env={'PATH': '/usr/bin:/bin'})
        return {'ok': p.returncode == 0, 'rc': p.returncode,
                'stdout': p.stdout[:3000].decode('utf-8', 'replace')}
    except subprocess.TimeoutExpired:
        return {'ok': False, 'rc': 124, 'stdout': 'check timed out'}


def safe_rel(s):
    q = PurePosixPath(s)
    return (bool(s) and len(s) <= 160 and not q.is_absolute() and str(q) == s and
            all(not part.startswith('.') and part and all(c.isalnum() or c in '-_.' for c in part)
                for part in q.parts))


def dispatch(work, library, checks, op, args):
    path = args.get('path', '')
    if op == 'check':
        name = args.get('name', '')
        if name not in checks:
            return {'op': op, 'name': name, 'ok': False, 'rc': 2, 'stdout': 'unknown check'}
        return {'op': op, 'name': name, **check(work, checks[name])}
    e = {'op': op, 'path': path, 'ok': False}
    if op == 'read' and path in ('.', 'protocols'):
        files = (sorted(library['protocols']) if path == 'protocols' else
                 sorted([str(p.relative_to(work)) for p in work.rglob('*') if p.is_file()] +
                        ['protocols/', 'manifest.json', 'casm-router-preset.txt']))
        return dict(e, ok=True, text='\n'.join(files))
    if not safe_rel(path):
        return dict(e, text='invalid workspace-relative path')
    if path in ('casm-router-preset.txt', 'manifest.json') or path.startswith('protocols/'):
        if op != 'read' or path not in library['files']:
            return dict(e, text='unavailable catalog path')
        text = library['files'][path]
        return dict(e, ok=True, text=text, sha256=sha(text.encode()))
    f = work / path
    if op == 'read':
        if not f.is_file():
            return dict(e, text='no such fixture file')
        text = f.read_text(); return dict(e, ok=True, text=text, sha256=sha(text.encode()))
    if op != 'write' or len(args.get('content', '').encode()) > 18000 or f.is_dir():
        return dict(e, text='write rejected')
    text = args['content']; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)
    return dict(e, ok=True, content=text, sha256=sha(text.encode()), text=f'wrote {path}')


def main():
    control = Path(os.environ['CASM_TRIAL']); op = sys.argv[1]; args = json.load(sys.stdin)
    events = control / 'actions.jsonl'
    if events.exists() and len(events.read_bytes().splitlines()) >= 24:
        raise SystemExit('tool-call cap')
    lib = json.loads((control / 'arm.json').read_text()); checks = json.loads((control / 'checks.json').read_text())
    e = dispatch(control / 'work', lib, checks, op, args)
    # Exact catalog bytes live at the frozen commit; don't repeat them in every event.
    logged = {k: v for k, v in e.items() if k != 'text' or not e['ok']}
    with events.open('a') as out: out.write(json.dumps(logged, ensure_ascii=False) + '\n')
    print(json.dumps({'ok': e['ok'], 'text': e.get('text', f"exit {e.get('rc')}\n{e.get('stdout', '')}")}))


if __name__ == '__main__':
    main()
