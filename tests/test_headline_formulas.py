"""The five formulas behind the upper bounds, clause by clause, at full size.

The exhaustive audit compares formula and definition only where every colouring
can be listed, up to 12 cells. A clause that is wrong only at 52 to 84 cells
would turn a colourable row into a "refutation", and every proof of it would
still check. So here each clause of the formula that was refuted must follow
from the definition, written out again without the encoder's own helpers.
"""
import itertools
import json
import random
from pathlib import Path

import pytest

pytest.importorskip("pysat")

from pysat.solvers import Cadical195

import cube_certify
import verify_all
import vdw4

VDW = Path(verify_all.VDW)
CLAIMS = [(seq, claim[0], claim[2], claim[3]) for seq, claim in verify_all.CLAIMS.items()]


@pytest.mark.parametrize(('seq', 'targets', 'j', 'n'), CLAIMS)
def test_every_clause_of_the_refuted_formula_follows_from_the_definition(seq, targets, j, n):
    cnf, _pool, v = vdw4.build(n, j, targets, symbreak=False, revsym=False)
    colours = range(len(targets) + 1)
    cell = {v(i, c): (i, c) for i in range(1, n + 1) for c in colours}
    wildcard = {v(i, 0) for i in range(1, n + 1)}

    expected = {frozenset(v(i, c) for c in colours) for i in range(1, n + 1)}
    expected |= {frozenset((-v(i, a), -v(i, b))) for i in range(1, n + 1)
                 for a, b in itertools.combinations(colours, 2)}
    for c, t in enumerate(targets, start=1):
        for first in range(1, n + 1):
            for last in range(first + t - 1, n + 1, t - 1):
                step = (last - first) // (t - 1)
                expected.add(frozenset(-v(first + m * step, c) for m in range(t)))

    clauses = [frozenset(c) for c in cnf]
    budget = [c for c in clauses if any(abs(lit) not in cell for lit in c)]
    assert set(clauses) - set(budget) == expected
    # What is left may speak of wildcards and of its own counters, nothing else.
    assert all(abs(lit) in wildcard or abs(lit) not in cell for c in budget for lit in c)

    # It must allow every choice of j wildcards and no choice of j + 1.
    rng = random.Random(f'{seq} {n} {j}')
    with Cadical195(bootstrap_with=[list(c) for c in budget]) as solver:
        for size, allowed in ((j, True), (j + 1, False)):
            chosen = [range(1, size + 1), range(n - size + 1, n + 1)]
            chosen += [rng.sample(range(1, n + 1), size) for _ in range(100)]
            for spent in map(set, chosen):
                units = [v(i, 0) if i in spent else -v(i, 0) for i in range(1, n + 1)]
                assert solver.solve(assumptions=units) is allowed, sorted(spent)


@pytest.mark.parametrize(('seq', 'targets', 'j', 'n'), CLAIMS)
def test_the_committed_records_name_that_formula(seq, targets, j, n):
    sha = cube_certify.base_formula(n, j, targets)[4]
    run = VDW / f'cube_run_n{n}_j{j}_k{verify_all.CUBE_DEPTH[seq]}'
    records = [json.loads(line) for line in (run / 'results.jsonl').read_text().splitlines()]
    assert records
    assert {r['formula_sha256'] for r in records} == {sha}
