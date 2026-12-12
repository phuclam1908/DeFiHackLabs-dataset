"""Verify the flat compile report and build its sole exception from original units."""
import argparse
import json
import subprocess
from pathlib import Path

if __package__:
    from . import compile_check, release as base
else:
    import compile_check
    import release as base

ROOT = base.ROOT
REPORT = ROOT / 'csv/compile_report.csv'
RECEIPT = ROOT / 'metadata/build_receipt.json'


def build_request(folder, row):
    config = base.read(folder / 'compiler.json')['implementation']
    source = folder / 'source/implementation'
    sources = {}
    for path in sorted(source.rglob('*.sol')):
        base.require(path.resolve() == path.absolute(), str(path))
        sources[path.relative_to(source).as_posix()] = {'content': path.read_bytes().decode()}
    unit, target = config['ContractFileName'], config['ContractName']
    base.require(unit in sources and target == row['contract_name'] and
                 config['CompilerVersion'].split('+')[0].lstrip('v') == row['version_used']
                 and config['EVMVersion'] == 'Default' and not row['evm']
                 and row['via_ir'] == '0' and config['OptimizationUsed'] == row['optimize']
                 and config['Runs'] == row['runs'], 'Implementation settings mismatch')
    return dict(language='Solidity', sources=sources, settings=dict(
        optimizer=dict(enabled=row['optimize'] == '1', runs=int(row['runs'])),
        outputSelection={unit: {target: ['evm.bytecode.object']}}))


def compile_units(request, version):
    binary = compile_check.solc_bin(version)
    base.require(binary, 'Missing solc ' + version)
    proc = subprocess.run([binary, '--standard-json'], input=base.encode(request),
                          capture_output=True, timeout=300, check=True)
    output = json.loads(proc.stdout)
    base.require(not any(e['severity'] == 'error' for e in output.get('errors', [])),
                 'Standard JSON compilation failed')
    unit, = request['settings']['outputSelection']
    name, = request['settings']['outputSelection'][unit]
    code = output['contracts'][unit][name]['evm']['bytecode']['object']
    base.require(bool(code), 'Missing target bytecode')
    return dict(compiler_sha256=base.digest(Path(binary).read_bytes()),
                target_object_sha256=base.digest(code.encode()))


def verify(fresh=None, write=False):
    if fresh:
        base.require(fresh.resolve() != REPORT.resolve() and fresh.read_bytes() == REPORT.read_bytes(),
                     'Run compile_check.py to a separate path and inspect any differences')
    base.require(not write or fresh, 'Cannot write without a fresh report')
    report = base.keyed(base.table(REPORT), 'sample_id')
    catalog = base.keyed(base.read(base.CAT)['records'], 'sample_id')
    base.require(len(report) == 265 and report.keys() == catalog.keys(), 'Build inventory')
    exceptions = []
    for sid, row in report.items():
        record = catalog[sid]
        base.require(row['solc_available'] == '1' and row['solc_ok'] in ('0', '1')
                     and record['path'] == row['labeled_path']
                     and record['compile_pass'] == (row['solc_ok'] == '1')
                     and base.digest((ROOT / record['path']).read_bytes()) == record['sha256'], sid)
        if row['solc_ok'] == '0':
            exceptions.append(row)
    base.require(len(exceptions) == 1 and exceptions[0]['project'] == 'Premia', 'Reassess exceptions')
    row = exceptions[0]
    request = build_request((ROOT / row['labeled_path']).parents[1], row)
    stamp = (compile_units(request, row['version_used']) if fresh
             else base.read(RECEIPT)['implementation_build'])
    for key in ('compiler_sha256', 'target_object_sha256'):
        base.require(len(bytes.fromhex(stamp[key])) == 32, key)
    data = dict(flat_report_sha256=base.digest(REPORT.read_bytes()),
                catalog_sha256=base.digest(base.CAT.read_bytes()),
                flat_pass=len(report)-len(exceptions), any_layout_pass=len(report),
                exception_id=row['sample_id'], version=row['version_used'],
                implementation_units=len(request['sources']),
                input_sha256=base.digest(base.encode(request)), implementation_build=stamp)
    if write:
        RECEIPT.write_bytes(base.encode(data))
    base.require(RECEIPT.read_bytes() == base.encode(data), 'Build receipt mismatch')
    return data


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fresh-report', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    print(base.encode(verify(args.fresh_report, args.write)).decode())
