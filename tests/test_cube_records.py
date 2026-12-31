import json
import math
import pathlib
import re
import shutil
import subprocess
import sys

import pytest

import verify_all

GOOD = {'cube': [1, 2], 'verdict': 'VERIFIED', 'proof_bytes': 7, 'proof_sha256': 'ab' * 32, 'solve_s': 1.0, 'check_s': 1.0}


def test_a_proved_record_is_sound():
    assert verify_all.unsound([GOOD, {**GOOD, 'cube': [2, 1], 'proof_sha256': 'cd' * 32}]) == []


@pytest.mark.parametrize('wrong', [
    {'verdict': 'NOT_VERIFIED'}, {'verdict': None}, {'proof_bytes': 0}, {'proof_bytes': None}, {'proof_bytes': '7'}, {'proof_bytes': True},
    {'proof_sha256': '0' * 64}, {'proof_sha256': ''}, {'proof_sha256': None}, {'proof_sha256': 'AB' * 32}, {'proof_sha256': 'ab' * 31},
    {'proof_sha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'},
    {'solve_s': None}, {'check_s': None}, {'check_s': '1'}, {'solve_s': -1}, {'solve_s': True},
    {'solve_s': float('nan')}, {'check_s': float('nan')}, {'solve_s': float('inf')}])
def test_a_record_without_a_proof_behind_it_is_named(wrong):
    assert verify_all.unsound([GOOD, {**GOOD, 'cube': [2, 1], 'proof_sha256': 'cd' * 32, **wrong}]) == [[2, 1]]


def test_one_proof_cannot_stand_for_two_cubes():
    assert verify_all.unsound([GOOD, {**GOOD, 'cube': [2, 1]}]) == [[2, 1]]
    seen = set()
    assert verify_all.unsound([GOOD], seen) == []
    assert verify_all.unsound([GOOD], seen) == [[1, 2]], 'nor for two families'


def test_a_new_proof_has_to_be_the_recorded_one():
    new = {**GOOD, 'crlf_bytes': 9, 'crlf_sha256': 'cd' * 32}
    assert verify_all.same_proof(new, GOOD)
    assert verify_all.same_proof(new, {**GOOD, 'proof_bytes': 9, 'proof_sha256': 'cd' * 32}), 'recorded on Windows'
    for wrong in ({'proof_bytes': 1}, {'proof_sha256': 'ef' * 32}, {'proof_bytes': 9}, {'proof_sha256': 'cd' * 32}):
        assert not verify_all.same_proof(new, {**GOOD, **wrong})
    assert not verify_all.same_proof({}, {})


def records(seq):
    _, _, j, n, _, _ = verify_all.CLAIMS[seq]
    with open(f'{verify_all.VDW}/cube_run_n{n}_j{j}_k{verify_all.CUBE_DEPTH[seq]}/results.jsonl', encoding='ascii') as fh:
        return [json.loads(line) for line in fh]


@pytest.mark.parametrize(('by', 'answer', 'cubes', 'others'), [
    ('drat-trim and cake_lpr', {}, (10, 0), (20, 0)), ('drat-trim and cake_lpr', {'proof_sha256': 'ab' * 32}, (0, 10), (20, 0)),
    ('drat-trim', {}, (0, 10), (0, 20))])
def test_the_gate_compares_the_new_proof_with_the_record(monkeypatch, tmp_path, by, answer, cubes, others):
    """main itself, two cubes of each family, with a prover that answers every cube with the record on file, then with another proof,
    then with proofs that the second checker was not asked about: those of the ladder (15) and of the compositions (5) are refused as well."""
    def prover(cmd, cwd):
        def after(flag):
            return cmd[cmd.index(flag) + 1]
        import drat_certify     # verify_all.main has put its folder on the path
        if '--ladder' in cmd:
            return 0, json.dumps([{'j': j, 'n': n, 'verdict': 'VERIFIED', 'checked_by': by} for n, j in drat_certify.rungs_for(after('--seq'), after('--ladder'))])
        if '--cubes' in cmd:
            cert = json.loads(pathlib.Path(after('--cubes')).with_name('exhaustive_cert.json').read_text(encoding='ascii'))
            pathlib.Path(after('--out')).write_text(json.dumps({**cert, 'tail': {**cert['tail'], 'checked_by': by}}))
        if '--only' in cmd:
            seq = next(s for s, c in verify_all.CLAIMS.items() if str(c[3]) == after('--n'))
            cube = [int(x) for x in after('--only').split(',')]
            out = pathlib.Path(after('--run-dir'))
            out.mkdir()
            (out / 'results.jsonl').write_text(json.dumps({**next(r for r in records(seq) if r['cube'] == cube), 'checked_by': by, **answer}))
        return 0, ''
    tool = tmp_path / 'tool'
    tool.touch()
    passed, failed = [], []
    for name, value in {'run': prover, '_pass': passed, '_fail': failed, '_skip': [], 'REQUIRE_DRAT': False, 'PROVE_AGAIN': 1}.items():
        monkeypatch.setattr(verify_all, name, value)
    monkeypatch.setattr(sys, 'argv', ['verify_all.py', '--cubes', '2'])
    for name in ('KISSAT', 'DRAT_TRIM', 'CAKE_LPR'):
        monkeypatch.setenv(name, str(tool))
    verify_all.main()
    def count(*words):
        return tuple(sum(any(word in name for word in words) for name in names) for names in (passed, failed))
    assert count('the recorded proof again') == cubes
    assert count('refutation is machine-checked', 'composition proof replayed') == others


@pytest.mark.parametrize(('argv', 'expected'), [([], 1), (['--fast'], 1), (['--cubes', '4'], 4), (['--cubes=3'], 3)])
def test_the_number_of_cubes(argv, expected):
    assert verify_all.cubes_wanted(argv) == expected


@pytest.mark.parametrize('argv', [['--cubes'], ['--cubes', '0'], ['--cubes=-3'], ['--cubes', 'x'], ['--cubes', '--fast']])
def test_a_number_that_is_none_ends_the_run(argv):
    with pytest.raises(SystemExit):
        verify_all.cubes_wanted(argv)


def test_the_whole_gate_refuses_the_hash_of_another_familys_proof(tmp_path):
    root = pathlib.Path(verify_all.ROOT)
    copy = tmp_path / 'copy'
    shutil.copytree(root, copy, ignore=shutil.ignore_patterns('.git', '__pycache__', '.pytest_cache'))
    (a, b) = (copy / 'vdw' / f'cube_run_{name}' / 'results.jsonl' for name in ('n52_j19_k8', 'n84_j4_k8'))
    rows = a.read_text(encoding='ascii').splitlines()
    other = json.loads(b.read_text(encoding='ascii').splitlines()[9])
    rows[5] = json.dumps({**json.loads(rows[5]), 'proof_bytes': other['proof_bytes'], 'proof_sha256': other['proof_sha256']})
    a.write_bytes(('\n'.join(rows) + '\n').encode())
    r = subprocess.run([sys.executable, 'verify_all.py', '--fast'], cwd=copy, capture_output=True, text=True, encoding='utf-8')
    assert r.returncode != 0
    assert [line for line in r.stdout.splitlines() if '[FAIL]' in line and 'per-cube refutations recorded' in line], r.stdout[-2000:]


@pytest.mark.parametrize('seq', sorted(verify_all.CLAIMS))
def test_the_committed_records_are_sound(seq):
    assert verify_all.unsound(records(seq)) == []
    assert verify_all.too_slow(records(seq)) == []


def test_a_long_time_needs_a_large_proof():
    """900 s took a cube out of the draw for good, whatever its proof."""
    large = {**GOOD, 'proof_bytes': 300_000_000, 'solve_s': 900.0}
    invented = {**large, 'cube': [2, 1], 'proof_bytes': 80_000_000}
    assert verify_all.too_slow([large, invented, {**invented, 'solve_s': 200.0}]) == [[2, 1]]


def test_what_the_draw_covers_is_what_is_written_down():
    """Four of each family on a Sunday, by chance. After w weeks m * (1 - 4/m)^w of the m records of a family are still
    waiting; with few left in all, none is with the probability e^-few."""
    every = [records(seq) for seq in verify_all.CLAIMS]
    never = [verify_all.cannot_be_drawn(recs) for recs in every]
    sizes = [len(recs) - n for recs, n in zip(every, never)]
    waits = [round(m / 4 / 52) for m in (min(sizes), max(sizes))]
    everything = sum(1 - math.exp(-sum(m * (1 - 4 / m) ** week for m in sizes)) for week in range(52 * 1000)) / 52
    invented = next(x for x in range(1, 1000) if (1 - x / max(sizes)) ** (4 * 52) < 0.05)
    root = pathlib.Path(verify_all.ROOT)
    for name, sentence, numbers in (
            ('README.md', r'every one is\s+drawn after some (\d+) years, and the (\d+) cubes that took more than five minutes\s+are never drawn', [265, sum(never)]),
            ('PRINCIPLES.md', r'waits (\d+) to (\d+) years on average, all are drawn after about (\d+), and the (\d+) that took over five minutes never', [*waits, 265, sum(never)]),
            ('PRINCIPLES.md', r'with (\d+) invented in one family, a year finds one of them with 95 per cent', [invented])):
        assert re.search(sentence, (root / name).read_text(encoding='utf-8')).groups() == tuple(map(str, numbers)), name
    assert abs(everything - 265) < 2.5


def test_every_affordable_cube_can_be_drawn():
    records = [{**GOOD, 'cube': [1, i], 'solve_s': i * 5} for i in range(1, 100)] + [{**GOOD, 'cube': [0, 0, 0, i]} for i in range(1, 9)]
    seen = {tuple(r['cube']) for _ in range(400) for r in verify_all.draw(records, 3)}
    assert seen == {tuple(r['cube']) for r in records if r['solve_s'] + r['check_s'] <= 300}
    assert all(len({tuple(r['cube']) for r in verify_all.draw(records, 3)}) == 3 for _ in range(20))
    assert verify_all.cannot_be_drawn(records) == sum(i * 5 + 1 > 300 for i in range(1, 100))
    slow = [{**GOOD, 'solve_s': 900.0}, {**GOOD, 'cube': [2, 2], 'solve_s': 700.0}]
    assert [r['cube'] for r in verify_all.draw(slow, 3)] == [[2, 2]], 'the cheapest when all are dear'
    assert verify_all.draw([], 3) == []
