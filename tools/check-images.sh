#!/usr/bin/env bash
# Fails if any image referenced by index.html is a byte-duplicate of another
# referenced image, or if a referenced file is missing.
# This is how the Feldjager/foliage mix-up slipped through: two names, one file.
set -euo pipefail
cd "$(dirname "$0")/.."

python3 - <<'PY'
import hashlib, re, sys, collections

html = open('index.html').read()
refs = sorted(set(re.findall(r'assets/[A-Za-z0-9_./-]+\.(?:jpg|png)', html)))

missing = [r for r in refs if not __import__('os').path.exists(r)]
by_hash = collections.defaultdict(list)
for r in refs:
    if r in missing:
        continue
    by_hash[hashlib.md5(open(r, 'rb').read()).hexdigest()].append(r)

dups = {h: v for h, v in by_hash.items() if len(v) > 1}

# The store callout deliberately reuses shelf renders, and the store callout
# is allowed to share frames with the leaderboard card. Anything else sharing
# a file under two names is a mistake.
SHARED_OK = ('flip-the-bottle-set', 'store-')
real = {}
for h, v in dups.items():
    names = [x.split('/')[-1] for x in v]
    if all(n.startswith(SHARED_OK) for n in names):
        continue
    real[h] = v

fail = False
if missing:
    print('MISSING FILES:'); [print('  ', m) for m in missing]; fail = True
if real:
    fail = True
    print('DUPLICATE IMAGES UNDER DIFFERENT NAMES:')
    for v in real.values():
        print('  ', ' == '.join(v))
if not fail:
    print(f'OK — {len(refs)} referenced images, no unexpected duplicates')
sys.exit(1 if fail else 0)
PY
