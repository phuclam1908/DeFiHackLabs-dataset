"""Build or check the local aggregate preview. No upload or network access."""
import argparse
import io
import re
import subprocess
import sys
import zipfile

if __package__:
    from . import release as base
else:
    import release as base

ROOT = base.ROOT
VERSION = '0.1.0-draft'
NAME = f'defi-incident-preview-{VERSION}.zip'
CONTENTS = ('CITATION.md', 'DATASET_CARD.md', 'coverage.csv', 'preview.html', 'statistics.json')
LOCK = ROOT / 'preview-files.sha256'


def checksums(files):
    return ''.join(f'{base.digest(data)}  {name}\n' for name, data in sorted(files.items())).encode()


def payload():
    base.require(base.read(base.CAT)['version'] == VERSION, 'Catalog version changed')
    overview = base.read(ROOT / 'metadata/summary.json')
    review = base.read(ROOT / 'metadata/review_summary.json')
    split = base.read(ROOT / 'splits/summary.json')
    counts = {key: review[key] for key in ('any_layout_pass', 'archive_metadata',
                                           'category_status', 'packaged_files')}
    counts.update(overview)
    stats = dict(version=VERSION, scope='aggregate_preview', counts=counts,
                 draft_partitions=split['partitions'], families=split['families'])
    return {
        'CITATION.md': (ROOT / 'CITATION.md').read_bytes(),
        'DATASET_CARD.md': (ROOT / 'DATASET_CARD.md').read_bytes(),
        'coverage.csv': (ROOT / 'metadata/coverage.csv').read_bytes(),
        'preview.html': (ROOT / 'preview.html').read_bytes(),
        'statistics.json': base.encode(stats),
    }


def archive(files):
    base.require(set(files) == set(CONTENTS), 'Unexpected preview member')
    for name, data in files.items():
        text = data.decode()
        base.require(not re.search(r'0x[0-9a-f]{40}|https?://|/home/|\.sol\b|<script\b|'
                                   r'run_crawl\.bat|BEGIN .*PRIVATE KEY', text, re.I), name)
        base.require(VERSION in text or name in ('coverage.csv', 'preview.html'), name)
    manifest = checksums(files)
    base.require(manifest == LOCK.read_bytes(), 'Review changed content before updating the lock')
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', compression=zipfile.ZIP_STORED) as z:
        for name, data in sorted({**files, 'SHA256SUMS': manifest}.items()):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data)
    return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--write', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args()
    for tool in ('review.py', 'splits.py', 'preview.py'):
        subprocess.run([sys.executable, '-B', str(ROOT / 'tools' / tool)],
                       check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
    data = archive(payload())
    target = ROOT / 'dist' / NAME
    checksum = target.with_suffix('.zip.sha256')
    digest = checksums({NAME: data})
    if args.write:
        target.parent.mkdir(exist_ok=True)
        for dest, blob in ((target, data), (checksum, digest)):
            base.require(not dest.is_symlink() and dest.resolve().is_relative_to(ROOT / 'dist'),
                         'Unsafe output path')
            dest.write_bytes(blob)
    base.require(target.is_file() and target.read_bytes() == data, 'Missing or modified ZIP')
    base.require(checksum.is_file() and checksum.read_bytes() == digest, 'Checksum mismatch')
    print(digest.decode(), end='')


if __name__ == '__main__':
    main()
