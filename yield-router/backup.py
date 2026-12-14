"""Keep the short-term trader's memory safe (owner 12-03: "make sure none of it is lost in the future").

live/live_paper.json (positions, every trade, learner lessons, viral stories), live/shadow.json (shadow books),
live/live_paper_log.md and live/theme_links.json (linker cache) stay out of git because they change every 30 s.
This module:
  - writes them atomically (temp file + rename) so a crash mid-write can't leave a half file;
  - copies them gzip-compressed to live/backup/ once an hour (committed with the rest of live/);
  - restores from live/backup/ when a state file is missing or unreadable, instead of starting over from $1,000.
Restore by hand: python3 backup.py restore
"""
import gzip, json, os, shutil, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); LIVE = os.path.join(HERE, 'live'); BK = os.path.join(LIVE, 'backup')
FILES = ['live_paper.json', 'shadow.json', 'live_paper_log.md', 'theme_links.json', 'test_account.json']   # 12-14: test account
EVERY = 3600
_last = [0.0]


def write_json(path, obj, indent=None):
    tmp = path + '.tmp'
    with open(tmp, 'w') as f: json.dump(obj, f, indent=indent)
    os.replace(tmp, path)


def _ok(path):
    if not os.path.exists(path) or os.path.getsize(path) == 0: return False
    if path.endswith('.json'):
        try: json.load(open(path))
        except Exception: return False
    return True


def backup(force=False):
    """Hourly gzip copies of every file that reads cleanly. Returns the names copied."""
    if not force and time.time() - _last[0] < EVERY: return []
    _last[0] = time.time(); os.makedirs(BK, exist_ok=True); done = []
    for n in FILES:
        src = os.path.join(LIVE, n)
        if not _ok(src): continue
        tmp = os.path.join(BK, n + '.gz.tmp')
        with open(src, 'rb') as a, open(tmp, 'wb') as raw, gzip.GzipFile(fileobj=raw, mode='wb', mtime=0) as b: shutil.copyfileobj(a, b)
        os.replace(tmp, os.path.join(BK, n + '.gz')); done.append(n)
    return done


def restore(name, force=False):
    """Bring back live/<name> from its backup when it is missing or unreadable (or always with force). True if restored."""
    dst = os.path.join(LIVE, name); src = os.path.join(BK, name + '.gz')
    if (not force and _ok(dst)) or not os.path.exists(src): return False
    if os.path.exists(dst): shutil.copy(dst, dst + '.broken')
    with gzip.open(src, 'rb') as a, open(dst + '.tmp', 'wb') as b: shutil.copyfileobj(a, b)
    os.replace(dst + '.tmp', dst)
    return _ok(dst)


if __name__ == '__main__':
    if sys.argv[1:] == ['restore']:
        for n in FILES: print(n, 'restored' if restore(n) else 'fine or no backup')
    else:
        print('backed up:', backup(force=True))
