"""Restore archived source units under their recorded filenames."""
import argparse
import json
from pathlib import Path

if __package__:
    from . import release as base
else:
    import release as base

PROOF = base.ROOT / 'metadata/restored_packages.json'
PROVENANCE = 'smartbugs_format/notion_marked_evidence/provenance.json'


def child(root, name):
    path = root / name
    base.require(name and Path(name).as_posix() == name and not Path(name).is_absolute()
                 and '..' not in Path(name).parts and path.suffix == '.sol'
                 and path.resolve() == path.absolute(), name)
    return path


def restore(upstream, write=False):
    upstream = upstream.resolve()
    provenance = upstream / PROVENANCE
    candidates = base.keyed([x for x in base.read(provenance)['candidates']
                             if x.get('raw_source_paths')], 'name')
    missing = base.keyed([x for x in base.table(base.ROOT / 'csv/index_all.csv')
                          if x['original_source_available'] == 'False'], 'sample_id')
    base.require(candidates.keys() == missing.keys() and len(missing) == 6, 'Recovery inventory')
    packages = {}
    outputs = {}
    for sid, row in missing.items():
        entry = candidates[sid]
        folder = (base.ROOT / row['labeled_path']).parents[1]
        meta = base.read(folder / 'meta.json')
        files = entry['raw_source_paths']
        base.require(folder.resolve().is_relative_to(base.ROOT) and meta['sample_id'] == sid
                     and entry['chain'] == row['chain'] and entry['source_address'] == row['address']
                     and entry['flatten_sha256'] == row['labeled_sha256'] ==
                     base.digest((base.ROOT / row['labeled_path']).read_bytes())
                     and len(files) == int(row['original_source_files']) ==
                     meta['original_verified_source_files'], sid)
        hashes = {}
        for i, (name, rel) in enumerate(sorted(files.items())):
            expected = f'restored_sources/{sid[:-4]}/{i:03}.sol'
            base.require(rel == (Path(PROVENANCE).parent / expected).as_posix(), sid)
            data = child(upstream, rel).read_bytes()
            destination = child(folder / 'source', name)
            base.require(not destination.exists() or destination.read_bytes() == data, name)
            outputs[destination] = data
            hashes[name] = base.digest(data)
        packages[sid] = dict(files=hashes, labeled_sha256=row['labeled_sha256'],
                             response_sha256=entry['replacement_metadata']['response_sha256'])
        meta.update(original_source_files_copied=len(files), original_source_available=True)
        outputs[folder / 'meta.json'] = (json.dumps(meta, indent=1, ensure_ascii=False) + '\n').encode()
    outputs[PROOF] = base.encode(dict(provenance_sha256=base.digest(provenance.read_bytes()),
                                     packages=packages))
    for path, data in outputs.items():
        if write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        base.require(path.read_bytes() == data, str(path))
    print(f'{len(packages)} packages, {sum(len(p["files"]) for p in packages.values())} files')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--upstream', required=True, type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    restore(args.upstream, args.write)
