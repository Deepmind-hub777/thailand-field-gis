"""Read-only verification of a pinned Git revision and optional external originals."""
import argparse, hashlib, json, subprocess, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / 'docs/atlas-baseline-v1.json').read_text(encoding='utf-8'))
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--assets', type=Path, help='directory containing the three original files')
parser.add_argument('--assets-only', action='store_true', help='skip Git in a standalone copy')
parser.add_argument('--ref', default=manifest['commit'], help='Git revision, e.g. HEAD')
opts = parser.parse_args()
if opts.assets_only and not opts.assets:
    parser.error('--assets-only requires --assets')
errors = []

def check(key, actual, expected):
    if actual != expected:
        errors.append(f'{key}: expected {expected}, found {actual}')

if not opts.assets_only:
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()
    try:
        ref = git('rev-parse', '--verify', '--end-of-options', opts.ref + '^{commit}')
        print('Git revision', ref)
        for path, expected in manifest['git_blobs'].items():
            record = git('ls-tree', ref, '--', path)
            check(path, record.split()[2] if record else 'missing', expected)
    except (OSError, subprocess.CalledProcessError) as e:
        errors.append(str(e))
else:
    print('SKIP Git')
if opts.assets:
    for filename, meta in manifest['originals'].items():
        path = opts.assets / filename
        try:
            check(filename+' bytes', path.stat().st_size, meta['bytes'])
            digest = hashlib.sha256()
            with path.open('rb') as f:
                for block in iter(lambda: f.read(1048576), b''):
                    digest.update(block)
            check(filename, digest.hexdigest(), meta['sha256'])
            if 'members' in meta:
                with zipfile.ZipFile(path) as z:
                    for name, sha in meta['members'].items():
                        check(name, hashlib.sha256(z.read(name)).hexdigest(), sha)
        except (OSError, KeyError, zipfile.BadZipFile) as e:
            errors.append(str(e))
else:
    print('SKIP external originals')
if errors:
    print(*errors, sep='\n', file=sys.stderr)
    sys.exit(1)
print('PASS requested fingerprint checks only')
