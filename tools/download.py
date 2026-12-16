"""Download a Paper Copilot public edition or historical version without Git or an account.

Python 3.10 or later. Install zstandard for compressed sources and historical frames.
"""

import argparse
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import re
import tempfile
import time
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

PUBLIC = ('openreview', 'paperlists')
CHUNK = 1024**2
HOST = 'https://huggingface.co/datasets/papercopilot/'


def commit(value):
    if not re.fullmatch('[a-f0-9]{40}', value):
        raise ValueError('Use the full 40-character revision')
    return value


def fetch(url, limit, span=None):
    headers = {'Accept-Encoding': 'identity', 'User-Agent': 'PaperCopilot-download/1'}
    if span:
        start, end = span
        if not 0 <= start <= end < limit:
            raise ValueError('Invalid historical frame')
        headers['Range'] = f'bytes={start}-{end}'
    for attempt in range(4):
        try:
            with urlopen(Request(url, headers=headers), timeout=120) as response:
                if span and response.status == 206:
                    if response.headers.get('Content-Range') != f'bytes {start}-{end}/{limit}':
                        raise ValueError('Wrong download range')
                    size = end - start + 1
                    data = response.read(size + 1)
                    if len(data) != size:
                        raise IOError('Incomplete archived version')
                    return data
                if response.status != 200:
                    raise IOError('Unexpected download response')
                data = response.read(limit + 1)
                if len(data) > limit:
                    raise ValueError('Oversized download')
                return data[start : end + 1] if span else data
        except (OSError, HTTPException, URLError) as exc:
            if attempt == 3 or (isinstance(exc, HTTPError) and exc.code in (401, 403, 404)):
                raise RuntimeError('Could not retrieve ' + url) from None
            time.sleep(2**attempt)


def catalog(kind, revision=None):
    if kind not in PUBLIC:
        raise ValueError('Select a public dataset')
    root = HOST + kind + '/resolve/'
    pin = commit(revision) if revision else 'main'
    info = json.loads(fetch(root + pin + '/catalog.json', 32 * CHUNK))
    if info['version'] != 1 or info['dataset'] != kind:
        raise ValueError('Unexpected catalog')
    return root + commit(info['revision']) + '/', info


def choose(index, path, oid):
    matches = [
        v
        for v in index['versions']
        if v['path'] == path and (v['oid'] == commit(oid) if oid else v['current'])
    ]
    if len(matches) != 1:
        raise ValueError('No unique match. List versions using the original path and --versions.')
    return matches[0]


def download(root, index, record, output):
    name = record['download']
    meta = index['files'][name]
    if (
        not re.fullmatch(r'[a-zA-Z0-9_./+-]+', name)
        or any(s in ('', '.', '..') for s in name.split('/'))
        or not 0 < meta['bytes'] <= 1024 * CHUNK
        or not 0 < record['bytes'] <= 2048 * CHUNK
    ):
        raise ValueError('Unexpected download metadata')
    span = None
    digest = meta['sha256']
    if 'offset' in record:
        start = record['offset']
        span = start, start + record['packed_bytes'] - 1
        digest = record['packed_sha256']
    if output.exists() or output.is_symlink():
        raise FileExistsError('Choose a new output file')
    payload = fetch(root + quote(name), meta['bytes'], span)
    if hashlib.sha256(payload).hexdigest() != digest:
        raise ValueError('The downloaded file failed its checksum')
    source = io.BytesIO(payload)
    if span or name.endswith('.zst'):
        try:
            import zstandard
        except ImportError:
            raise RuntimeError('Install zstandard with python -m pip install zstandard') from None
        source = zstandard.ZstdDecompressor().stream_reader(source)
    output.parent.mkdir(parents=True, exist_ok=True)
    with contextlib.closing(source), tempfile.NamedTemporaryFile(dir=output.parent) as temp:
        h = hashlib.sha256()
        for block in iter(lambda: source.read(CHUNK), b''):
            if temp.tell() + len(block) > record['bytes']:
                raise ValueError('Oversized record')
            temp.write(block)
            h.update(block)
        if temp.tell() != record['bytes'] or h.hexdigest() != record['sha256']:
            raise ValueError('The restored file failed its checksum')
        temp.flush()
        os.link(temp.name, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dataset', choices=PUBLIC)
    parser.add_argument('path', nargs='?', help='Original filename in the catalog')
    parser.add_argument('--revision', help='Hugging Face commit containing catalog.json')
    parser.add_argument('--oid', help='Version identifier shown by --versions')
    parser.add_argument('--versions', action='store_true', help='Include all earlier versions')
    parser.add_argument('--out', type=Path, help='New file for decompressed JSON or JSON Lines')
    args = parser.parse_args()
    if args.out and (not args.path or args.versions) or args.oid and not args.out:
        parser.error('Specify a path and --out to download a version')
    root, info = catalog(args.dataset, args.revision)
    if args.out:
        entry = choose(info, args.path, args.oid)
        if entry.get('quality'):
            print('Warning:', entry['quality'])
        download(root, info, entry, args.out)
        print(entry['sha256'], args.out)
        return
    for item in info['versions']:
        if (args.versions or item['current']) and (not args.path or args.path == item['path']):
            print(
                item['path'],
                item['oid'],
                'current' if item['current'] else 'earlier',
                item['records'],
                item.get('quality', ''),
                sep='\t',
            )


if __name__ == '__main__':
    main()
