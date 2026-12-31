"""cake_lpr alone: it accepts a real proof and refuses false ones that drat-trim is made to let through.

Needs kissat, drat-trim and cake_lpr (tools/build_proof_tools.sh). Without them the tests skip, except in the CI job
that builds the three: there REQUIRE_PROOF_TOOLS=1 makes a missing tool an error.
"""
import os
import subprocess

import pytest

pytest.importorskip('pysat')

import cube_certify
import drat_certify

TOOLS, _ = drat_certify.find_tools()
MISSING = {'kissat', 'drat_trim', 'cake_lpr'} - set(TOOLS)
assert not (MISSING and os.environ.get('REQUIRE_PROOF_TOOLS')), f'not found: {MISSING}'
pytestmark = pytest.mark.skipif(bool(MISSING), reason='needs kissat, drat-trim, cake_lpr')

CUBE = 1, 2, 1, 1, 2, 2     # a cube of a(8) = 31 of A217005. At 30 cells the formula without a cube has a solution.


def formula(n, cube=()):
    body, nvars, nclauses, v, _ = cube_certify.base_formula(n, 8, [3, 3])
    return [f'p cnf {nvars} {nclauses + len(cube)}', *body.splitlines(), *(f'{v(i + 1, c)} 0' for i, c in enumerate(cube))]


def write(path, lines):
    path.write_text('\n'.join(lines) + '\n', newline='\n')
    return str(path)


@pytest.fixture(scope='module')
def proof(tmp_path_factory):
    """The refutation of the cube with the reasons of every step, line by line, as drat-trim writes it for cake_lpr."""
    where = tmp_path_factory.mktemp('proof')
    cnf, drat, lrat = write(where / 'cnf', formula(31, CUBE)), str(where / 'drat'), where / 'lrat'
    assert subprocess.run([TOOLS['kissat'], '-q', '--no-binary', cnf, drat], capture_output=True).returncode == 20
    subprocess.run([TOOLS['drat_trim'], cnf, drat, '-L', str(lrat)], capture_output=True)
    lines = lrat.read_text().splitlines()
    assert len(lines) > 20 and lines[-1].split()[1] == '0' and len(lines[-1].split()) > 4, 'ends in the empty clause'
    return lines


@pytest.fixture
def judge(tmp_path):
    """The gate's own check of a proof, with a drat-trim that accepts everything."""
    believer = tmp_path / 'drat-trim'
    write(believer, ['#!/bin/sh', 'test $# -lt 4 || cp "$2" "$4"', 'echo s VERIFIED'])
    believer.chmod(0o755)

    def ask(cnf, lrat):
        files = write(tmp_path / 'cnf', cnf), write(tmp_path / 'proof', lrat)
        tools = {'drat_trim': str(believer)}
        assert drat_certify.replay(tools, *files)['verdict'] == 'VERIFIED', 'alone it is believed'
        return drat_certify.replay({**tools, 'cake_lpr': TOOLS['cake_lpr']}, *files)
    return ask


def test_a_proof_that_holds_is_accepted(proof, judge):
    assert judge(formula(31, CUBE), proof)['verdict'] == 'VERIFIED'


@pytest.mark.parametrize(('cells', 'cube', 'forge'), [
    (31, CUBE, lambda lines: []),
    (31, CUBE, lambda lines: lines[:len(lines) // 2]),
    (31, CUBE, lambda lines: lines[:-1]),
    (31, CUBE, lambda lines: [*lines[:-1], lines[-1].split()[0] + ' 0 0']),
    (31, CUBE, lambda lines: [*lines[:-1], lines[-1].split()[0] + ' 0 1 0']),
    (31, CUBE, lambda lines: [*lines[:-1], ' '.join(lines[-1].split()[:-2]) + ' 0']),
    (31, (), lambda lines: lines),
    (30, (), lambda lines: lines),
    (30, (), lambda lines: ['99999 0 1 0']),
], ids=['nothing', 'half', 'no last step', 'last step without reasons', 'with a wrong reason', 'with one reason less',
        'the cube left out', 'one cell less, where a colouring exists', 'invented'])
def test_a_false_proof_is_refused_by_the_second_checker_alone(proof, judge, cells, cube, forge):
    said = judge(formula(cells, cube), forge(proof))
    assert said['verdict'] == 'NOT_VERIFIED' and said['detail'].startswith('cake_lpr: '), said
