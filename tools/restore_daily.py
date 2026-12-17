"""Restore ICLR 2027 from public HTTPS and zstd. No checkout, Git LFS, login or Paperbot."""

import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from http.client import HTTPException

STREAMS = {'openreview': 'jsonl', 'paperlists': 'json'}
FIRST = '2026-11-06'
REFERENCE = '2026-12-12'
BASE = {
    'openreview': 'e5bdf43b1e8200b6c56b730cc0eb4959b1cdc644a55da88caf91920cdb95863f',
    'paperlists': '1e4bba7ea82cda92c1e3306a556a0dbf2887d2a79da197204bfca9d19b7ec859',
}


def commit(oid):
    if not re.fullmatch('[0-9a-f]{40}', oid):
        raise ValueError('Expected a pinned commit')
    return oid


def download(url, target, digest=None, size=None):
    for attempt in range(4):
        try:
            get = Request(url, headers={'User-Agent': 'PaperCopilot-archive/1'})
            h = hashlib.sha256()
            with urlopen(get, timeout=90) as response, target.open('wb') as output:
                for chunk in iter(lambda: response.read(1024 * 1024), b''):
                    output.write(chunk)
                    h.update(chunk)
                    if output.tell() > (size if size is not None else 50 * 1024**2):
                        raise ValueError('Unexpected download size')
            if (digest and h.hexdigest() != digest) or (size is not None and target.stat().st_size != size):
                raise IOError('Archive checksum mismatch')
            return
        except (OSError, HTTPException, URLError) as exc:
            if attempt == 3 or (isinstance(exc, HTTPError) and exc.code in (401, 403)):
                raise RuntimeError('Unable to verify download ' + target.name) from None
            time.sleep(2**attempt)


def unpack(packed, dest, expected, base=None):
    binary = Path(sys.executable).with_name('zstd')
    command = [str(binary) if binary.is_file() else 'zstd', '-qdc', '-M512MB']
    if base:
        command.append('--patch-from=' + str(base))
    with dest.open('wb') as out:
        subprocess.run(command + ['--', str(packed)], check=True, stdout=out, timeout=240)
    h = hashlib.sha256()
    with dest.open('rb') as f:
        for chunk in iter(lambda: f.read(1024**2), b''):
            h.update(chunk)
    if h.hexdigest() != expected:
        raise ValueError('Restored SHA-256 mismatch for ' + dest.name)


ROOT = 'https://huggingface.co/datasets/papercopilot/openreview'
FOLDER = 'venues/iclr/iclr2027/'
INITIAL_SHA = '15fdf252da1c8885304b90ee2f1894728ae4015106595428474bbdbcb0ed2ba2'
FORMAT = 'iclr2027-json-v1'


def paper_array(lines, destination=None):
    """Stream the exact Paperbot JSON array for an ICLR 2027 observation."""
    digest = hashlib.sha256()
    count = 0

    def send(chunk):
        digest.update(chunk)
        if destination is not None:
            destination.write(chunk)

    send(b'[\n')
    for line in lines:
        if not line.strip():
            continue
        paper = json.loads(line)
        key = paper['id']
        if not key or 'paper_id' in paper or 'openreview_forum' in paper:
            raise ValueError('Unexpected ICLR 2027 source identifiers')
        paper.update(paper_id='or:' + key, openreview_forum=key)
        if count:
            send(b',\n')
        body = json.dumps(paper, indent=4, ensure_ascii=True, allow_nan=False)
        send(('    ' + body.replace('\n', '\n    ')).encode('ascii'))
        count += 1
    send(b'\n]')
    return digest.hexdigest(), count


def check_calendar(calendar):
    if calendar['version'] != 1 or calendar['paperlist_format'] != FORMAT:
        raise ValueError('Unsupported observation calendar')
    by_day = {}
    for name, row in calendar['snapshots'].items():
        day = datetime.date.fromisoformat(row['completed_at'][:10])
        if (
            name != day.strftime('iclr2027.%m%d%Y.jsonl.zst')
            or row['archive'] != name
            or row['conf'] != 'iclr'
            or row['year'] != 2027
            or not 0 < row['packed_bytes'] < 1024**3
            or row['papers'] <= 0
            or not all(
                re.fullmatch('[0-9a-f]{64}', row[k])
                for k in ('sha256', 'packed_sha256', 'paperlist_sha256')
            )
        ):
            raise ValueError('Invalid capture in the ICLR 2027 calendar')
        by_day[day.isoformat()] = row
    if (
        not by_day
        or min(by_day) != FIRST
        or calendar['latest'] != max(by_day)
        or len(by_day)
        != (datetime.date.fromisoformat(max(by_day)) - datetime.date.fromisoformat(FIRST)).days + 1
        or by_day[FIRST]['sha256'] != INITIAL_SHA
        or by_day[REFERENCE]['sha256'] != BASE['openreview']
        or by_day[REFERENCE]['paperlist_sha256'] != BASE['paperlists']
    ):
        raise ValueError('Missing dates or incorrect initial or reference capture')
    return by_day


def restore_calendar(key, work, out, revision=None):
    if revision is None:
        download('https://huggingface.co/api/datasets/papercopilot/openreview', work / 'head')
        revision = json.loads((work / 'head').read_bytes())['sha']
    url = ROOT + '/resolve/' + commit(revision) + '/'
    download(url + FOLDER + 'meta.json', work / 'calendar')
    days = check_calendar(json.loads((work / 'calendar').read_bytes()))
    if key == 'latest':
        key = max(days)
    if key is not None and key not in days:
        raise ValueError('No capture on that date')
    if key is None:
        first = days[FIRST]
        download(
            url + 'venues/iclr/iclr2027.init.jsonl.zst',
            work / 'first.zst',
            first['packed_sha256'],
            first['packed_bytes'],
        )
    for day in sorted(days) if key is None else [key]:
        row = days[day]
        download(
            url + FOLDER + row['archive'], work / 'full.zst', row['packed_sha256'], row['packed_bytes']
        )
        raw = out / 'iclr2027.jsonl'
        unpack(work / 'full.zst', raw, row['sha256'])
        with raw.open('rb') as stream, (out / 'iclr2027.json').open('wb') as paper:
            digest, count = paper_array(stream, None if key is None else paper)
        if digest != row['paperlist_sha256'] or count != row['papers']:
            raise ValueError('The reconstructed paper list differs from this observation')
        print(day, count, 'papers and both SHA-256 hashes verified', flush=True)
    print('OpenReview revision', revision, flush=True)


def selection(revisions):
    if set(revisions) != set(STREAMS) or not all(revisions.values()):
        raise ValueError('Supply both legacy index revisions')
    return {k: commit(v) for k, v in revisions.items()}


def index(kind, work, revision):
    repo = 'papercopilot/' + kind
    root = (
        'https://huggingface.co/datasets/' + repo + '/resolve/' + commit(revision) + '/archives/iclr2027/'
    )
    path = work / (kind + '-meta.json')
    download(root + 'meta.json', path)
    info = json.loads(path.read_bytes())
    if (
        info['version'] != 1
        or info['dataset'] != repo
        or info['reference'] != REFERENCE
        or info['initial'] != FIRST
        or info['days'][REFERENCE]['sha256'] != BASE[kind]
    ):
        raise ValueError('Wrong restoration references')
    return root, info


def full(kind, key, entry, work, dest):
    when = datetime.date.fromisoformat(key)
    prefix = 'venues/iclr/iclr2027/' if kind == 'openreview' else 'iclr/iclr2027/'
    name = prefix + when.strftime('iclr2027.%m%d%Y.') + STREAMS[kind] + '.zst'
    if entry['path'] != name or not 0 < entry['bytes'] < 1024**3:
        raise ValueError('Unexpected archive location')
    url = (
        'https://huggingface.co/datasets/papercopilot/'
        + kind
        + '/resolve/'
        + commit(entry['revision'])
        + '/'
    )
    download(url + name, work / 'full.zst', entry['packed_sha256'], entry['bytes'])
    unpack(work / 'full.zst', dest, entry['sha256'])


def restore(key, output, revisions=None, prefer_full=False):
    verify = key is None
    if not verify:
        if (key != 'latest' and datetime.date.fromisoformat(key).isoformat() != key) or output.exists():
            raise ValueError('Specify an ISO date and a new destination')
        output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=None if verify else output.parent) as tmp:
        work = Path(tmp)
        out = work / 'result'
        out.mkdir()
        # Two pins reproduce the former paired archives, even after their paths
        # have been retired from the default branches.
        if not revisions or not revisions.get('paperlists'):
            restore_calendar(key, work, out, (revisions or {}).get('openreview'))
            if not verify:
                os.rename(out, output)
            return
        pins = selection(revisions)
        data = {k: index(k, work, pins[k]) for k in STREAMS}
        calendar = sorted(data['openreview'][1]['days'])
        if verify and (
            calendar != sorted(data['paperlists'][1]['days'])
            or calendar[0] != FIRST
            or len(calendar)
            != 1 + (datetime.date.fromisoformat(calendar[-1]) - datetime.date.fromisoformat(FIRST)).days
        ):
            raise ValueError('Missing archive day or mismatched index publications')
        if verify:
            raw = data['openreview'][1]
            hub = 'https://huggingface.co/datasets/papercopilot/openreview/resolve/' + commit(
                raw['revision']
            )
            download(hub + '/venues/iclr/iclr2027/meta.json', work / 'calendar')
            records = json.loads((work / 'calendar').read_bytes())['snapshots']
            if set(records) != {Path(row['path']).name for row in raw['days'].values()}:
                raise ValueError('The shared calendar differs from the archive index')
            for row in raw['days'].values():
                record = records[Path(row['path']).name]
                if (
                    record['sha256'] != row['sha256']
                    or record['completed_at'] != row['captured_at']
                    or any(record[k] != row[k] for k in ('papers', 'ratings'))
                ):
                    raise ValueError('Wrong calendar entry')
            first = raw['days'][FIRST]
            download(
                hub + '/venues/iclr/iclr2027.init.jsonl.zst',
                work / 'init.zst',
                first['packed_sha256'],
                first['bytes'],
            )
            unpack(work / 'init.zst', work / 'init.jsonl', first['sha256'])
        for current in calendar if verify else [key]:
            entries = {k: data[k][1]['days'][current] for k in STREAMS}
            for field in ('raw_sha256', 'captured_at', 'papers', 'ratings'):
                if entries['openreview'][field] != entries['paperlists'][field]:
                    raise ValueError('Inconsistent archive pair. Retry after publication finishes.')
            if entries['openreview']['raw_sha256'] != entries['openreview']['sha256']:
                raise ValueError('Mismatched source identity')
            for kind, ext in STREAMS.items():
                root, info = data[kind]
                item = entries[kind]
                restored = out / ('iclr2027.' + ext)
                if verify or prefer_full or 'patch' not in item:
                    full(kind, current, item, work, restored)
                if 'patch' in item and (verify or not prefer_full):
                    if item['patch'] != 'archives/iclr2027/' + current + '.patch.zst':
                        raise ValueError('Unexpected patch path')
                    base = work / ('base.' + ext)
                    if not base.exists():
                        full(kind, REFERENCE, info['days'][REFERENCE], work, base)
                    download(root + current + '.patch.zst', work / 'patch.zst', item['patch_sha256'])
                    unpack(work / 'patch.zst', restored, item['sha256'], base)
            print(
                current,
                entries['openreview']['papers'],
                'papers and both SHA-256 hashes verified',
                flush=True,
            )
        if verify:
            print('Verified', len(calendar), 'dates and all available independent patches')
        else:
            os.rename(out, output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--date')
    group.add_argument('--verify-all', action='store_true')
    parser.add_argument('--out', type=Path)
    parser.add_argument(
        '--full', action='store_true', help='Use full files with paired historical revisions'
    )
    parser.add_argument('--openreview-revision')
    parser.add_argument('--paperlists-revision')
    args = parser.parse_args()
    if bool(args.date) != bool(args.out):
        parser.error('Use --date with --out, or --verify-all alone')
    restore(
        args.date,
        args.out,
        {'openreview': args.openreview_revision, 'paperlists': args.paperlists_revision},
        args.full,
    )
