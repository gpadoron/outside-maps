"""Puts the recorded sentences on the site.   python tools/recordings.py <folder of the branch 'voice'> <site folder>
Takes only b/<lang>.tsv.gz and the sounds that it names, and only when all of them are right. A wrong set is left out, and the app then uses the phone's own voice."""
import sys, os, re, gzip, glob, hashlib, shutil
A, S = sys.argv[1], sys.argv[2]; n = size = 0
for ix in sorted(glob.glob(A + '/b/??.tsv.gz')):
    lang = os.path.basename(ix)[:2]; use = set()
    try:
        for row in gzip.open(ix, 'rt', encoding='utf-8'):
            text, at, ms, name = row.rstrip('\n').split('\t'); assert re.fullmatch('[0-9a-f]{16}', name) and len(at.split(',')) == len(text.split(' ')) and 300 <= int(ms) <= 15000, row[:60]
            f = f'{A}/b/{lang}/{name}.ogg'; assert not os.path.islink(f) and os.path.isfile(f), name; b = open(f, 'rb').read(); assert b[:4] == b'OggS' and hashlib.sha1(b).hexdigest()[:16] == name, name; use.add(name); size += len(b)
        assert len(use) > 50, 'only %d sounds' % len(use)
    except Exception as e: print('::warning::recordings', lang, 'left out:', repr(e)[:150]); shutil.rmtree(f'{S}/b/{lang}', ignore_errors=True); continue
    os.makedirs(f'{S}/b/{lang}', exist_ok=True); n += len(use)
    for x in use: shutil.copyfile(f'{A}/b/{lang}/{x}.ogg', f'{S}/b/{lang}/{x}.ogg')
    shutil.copyfile(ix, f'{S}/b/{lang}.tsv.gz')
print('recordings on the site: %d, %.1f MB' % (n, size / 1e6))
