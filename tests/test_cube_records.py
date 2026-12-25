import json

import pytest

import verify_all

GOOD = {'cube': [1, 2], 'verdict': 'VERIFIED', 'proof_bytes': 7, 'proof_sha256': 'ab' * 32, 'solve_s': 1.0, 'check_s': 1.0}


def test_a_proved_record_is_sound():
    assert verify_all.unsound([GOOD, {**GOOD, 'cube': [2, 1], 'proof_sha256': 'cd' * 32}]) == []


@pytest.mark.parametrize('wrong', [
    {'verdict': 'NOT_VERIFIED'}, {'verdict': None}, {'proof_bytes': 0}, {'proof_bytes': None}, {'proof_bytes': '7'}, {'proof_bytes': True},
    {'proof_sha256': '0' * 64}, {'proof_sha256': ''}, {'proof_sha256': None}, {'proof_sha256': 'AB' * 32}, {'proof_sha256': 'ab' * 31},
    {'proof_sha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'}])
def test_a_record_without_a_proof_behind_it_is_named(wrong):
    assert verify_all.unsound([GOOD, {**GOOD, 'cube': [2, 1], 'proof_sha256': 'cd' * 32, **wrong}]) == [[2, 1]]


def test_one_proof_cannot_stand_for_two_cubes():
    assert verify_all.unsound([GOOD, {**GOOD, 'cube': [2, 1]}]) == [[2, 1]]


@pytest.mark.parametrize('seq', sorted(verify_all.CLAIMS))
def test_the_committed_records_are_sound(seq):
    targets, _, j, n, _, _ = verify_all.CLAIMS[seq]
    with open(f'{verify_all.VDW}/cube_run_n{n}_j{j}_k{verify_all.CUBE_DEPTH[seq]}/results.jsonl', encoding='ascii') as fh:
        assert verify_all.unsound([json.loads(line) for line in fh]) == []


def test_the_cubes_to_prove_again_are_drawn_from_the_hard_and_affordable_ones():
    records = [{**GOOD, 'cube': [1, i], 'solve_s': i} for i in range(1, 100)] + [{**GOOD, 'cube': [0, 0, 0, i]} for i in range(1, 9)]
    seen = {tuple(r['cube']) for _ in range(200) for r in verify_all.draw(records, 3)}
    assert len(seen) > 40, 'always the same ones'
    assert all(cube[:3] != (0, 0, 0) for cube in seen), 'three wildcards make a cube easy'
    assert max(cube[1] for cube in seen) < 60, 'dearer than a run can pay'
    assert all(len({tuple(r['cube']) for r in verify_all.draw(records, 3)}) == 3 for _ in range(20))
    slow = [{**GOOD, 'solve_s': 900.0}, {**GOOD, 'cube': [2, 2], 'solve_s': 700.0}]
    assert [r['cube'] for r in verify_all.draw(slow, 3)] == [[2, 2]], 'the cheapest when all are dear'
    assert verify_all.draw([], 3) == []
