"""Draft a reproducible, label-independent partition of the full inventory."""
import argparse
import hashlib
from collections import Counter, defaultdict
from itertools import combinations

if __package__:
    from . import release as base
else:
    import release as base

ROOT = base.ROOT
OUT = ROOT / 'splits'
SEED = 'defi-catalog-0.1.0-draft'
PARTS = ('train', 'validation', 'test')
WIDTH = 5
THRESHOLD = 65


def fingerprint(data):
    lines = [b' '.join(line.split()) for line in data.splitlines() if line.strip()]
    if not lines:
        raise ValueError('Empty input')
    return {hashlib.blake2b(b'\n'.join(lines[i:i+WIDTH]), digest_size=16).digest()
            for i in range(max(1, len(lines)-WIDTH+1))}


def near(left, right):
    small, large = sorted((len(left), len(right)))
    if not small or 100 * small < THRESHOLD * large:
        return False
    common = len(left & right)
    return 100 * common >= THRESHOLD * (small + large - common)


def identities(row):
    for key in ('case_id', 'group_id', 'sha256', 'source_tree_sha256'):
        if row[key]:
            yield key, row[key]
    for key in ('notion_url', 'project'):
        if row[key].strip():
            yield key, row[key].strip().casefold()
    for key in ('address', 'source_address'):
        if row[key].strip():
            yield 'address', row[key].strip().casefold()


def families(rows, prints):
    ids = sorted(rows)
    base.require(set(ids) == prints.keys(), 'Fingerprint inventory mismatch')
    groups = {sid: {sid} for sid in ids}
    keys = {sid: set(identities(rows[sid])) for sid in ids}
    links = []
    for a, b in combinations(ids, 2):
        reasons = {key for key, _ in keys[a] & keys[b]}
        if 'sha256' not in reasons and near(prints[a], prints[b]):
            reasons.add('near_duplicate')
        if reasons:
            shared = len(prints[a] & prints[b])
            total = len(prints[a]) + len(prints[b]) - shared
            links.append(dict(left=a, right=b, reasons='|'.join(sorted(reasons)),
                              shared=shared, union=total, jaccard=f'{shared/total:.5f}'))
            merged = groups[a] | groups[b]
            for sid in merged:
                groups[sid] = merged
    return {sid: base.digest('\n'.join(sorted(group)).encode())
            for sid, group in groups.items()}, links


def allocate(family):
    members = defaultdict(list)
    for sid, key in family.items():
        members[key].append(sid)
    # Largest remainders, breaking ties in favor of validation.
    n = len(family)
    targets = [n*8//10, n//10, n//10]
    order = sorted(range(3), key=lambda i: -(n * (8, 1, 1)[i] % 10))
    for i in order[:n-sum(targets)]:
        targets[i] += 1
    base.require(min(targets) > 0, 'Inventory too small')
    remaining = targets.copy()
    assignments = {}
    for key in sorted(members, key=lambda k: (-len(members[k]), base.digest((SEED+k).encode()))):
        # Integer comparisons avoid floating point tie-breaking differences.
        size = len(members[key])
        options = [i for i in range(3) if remaining[i] >= size]
        base.require(options, 'Cannot fit family without splitting it')
        pick = options[0]
        for i in options[1:]:
            if remaining[i]*targets[pick] > remaining[pick]*targets[i]:
                pick = i
        remaining[pick] -= size
        for sid in members[key]:
            assignments[sid] = PARTS[pick]
    base.require(not any(remaining), 'Unfilled partition')
    return assignments


def audit(rows, assignments, family, links):
    base.require(rows.keys() == assignments.keys() == family.keys(), 'Incomplete partition')
    base.require(set(assignments.values()) == set(PARTS), 'Invalid partitions')
    seen = {}
    for sid, row in rows.items():
        for key in [*identities(row), ('family', family[sid])]:
            base.require(seen.setdefault(key, assignments[sid]) == assignments[sid],
                         'Shared identity across partitions: ' + key[0])
    for edge in links:
        base.require(assignments[edge['left']] == assignments[edge['right']], 'Split related pair')


def build():
    index = ROOT / 'metadata/contracts.csv'
    source = ROOT / 'metadata/source_inventory.csv'
    rows = base.keyed(base.table(index), 'sample_id')
    trees = base.keyed(base.table(source), 'sample_id')
    catalog = base.keyed(base.read(base.CAT)['records'], 'sample_id')
    base.require(rows.keys() == trees.keys() == catalog.keys() and len(rows) == 265, 'Inventory')
    prints = {}
    for sid, row in rows.items():
        path = (ROOT / row['path']).resolve()
        base.require(path.is_relative_to(ROOT) and row['path'] == catalog[sid]['path'], sid)
        data = path.read_bytes()
        base.require(base.digest(data) == row['sha256'] == catalog[sid]['sha256'], sid)
        row['source_tree_sha256'] = trees[sid]['source_tree_sha256']
        prints[sid] = fingerprint(data)
    family, links = families(rows, prints)
    assignments = allocate(family)
    audit(rows, assignments, family, links)
    records = [dict(sample_id=s, partition=assignments[s], family_id=family[s]) for s in sorted(rows)]
    outputs = {'assignments.csv': base.csv_bytes(records), 'related_pairs.csv': base.csv_bytes(links)}
    stats = dict(status='draft_pending_family_and_case_review', seed=SEED, ids=len(rows),
                 families=len(set(family.values())), candidate_pairs=len(links),
                 pairs_checked=len(rows)*(len(rows)-1)//2,
                 pair_reasons=Counter(reason for edge in links for reason in edge['reasons'].split('|')),
                 window_lines=WIDTH, min_jaccard_percent=THRESHOLD, partitions={})
    for part in PARTS:
        ids = [s for s in sorted(rows) if assignments[s] == part]
        outputs[part+'.txt'] = ('\n'.join(ids)+'\n').encode()
        stats['partitions'][part] = dict(ids=len(ids), families=len({family[s] for s in ids}),
                                         case_groups=len({rows[s]['case_id'] for s in ids}),
                                         unique_hashes=len({rows[s]['sha256'] for s in ids}),
                                         chains=Counter(rows[s]['chain'] for s in ids),
                                         years=Counter(rows[s]['incident_date'][:4] for s in ids))
    outputs['summary.json'] = base.encode(stats)
    hashes = {str(p.relative_to(ROOT)): base.digest(p.read_bytes()) for p in (index, source, base.CAT)}
    hashes.update({'splits/'+name: base.digest(content) for name, content in outputs.items()})
    outputs['manifest.json'] = base.encode(hashes)
    return outputs, stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--write', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args()
    outputs, stats = build()
    if args.write:
        OUT.mkdir(exist_ok=True)
    for name, data in outputs.items():
        path = OUT / name
        if args.write:
            path.write_bytes(data)
        base.require(path.read_bytes() == data, 'Split drift: ' + name)
    print(base.encode(stats).decode())


if __name__ == '__main__':
    main()
