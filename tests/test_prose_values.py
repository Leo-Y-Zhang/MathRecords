"""Where one of the five values stands with its sequence or in a theorem, it has to be the right one.

The gate used to compare only the full sequence and the certificate, so the first lines of
the README could say A217058(12) = 58 and everything stayed green.
"""

import pathlib
import re
import subprocess
import sys

import pytest
import verify_all

ROOT = pathlib.Path(__file__).resolve().parents[1]
README = (ROOT / 'README.md').read_text(encoding='utf-8')


@pytest.mark.parametrize('doc,fewest', [('README.md', 20), ('PAPER.md', 15)])
def test_the_documents_state_only_the_claimed_values(doc, fewest):
    found, wrong = verify_all.stated_values((ROOT / doc).read_text(encoding='utf-8'))
    assert wrong == []
    assert found >= fewest


def test_a_wrong_value_is_noticed_wherever_it_stands():
    """Each value of the README in turn is raised by one: headline, text, heading, table."""
    places = list(verify_all.STATED_VALUE.finditer(README))
    assert {m['seq'] for m in places} == set(verify_all.CLAIMS)
    for m in places:
        start, end = m.span('value')
        text = README[:start] + str(int(m['value']) + 1) + README[end:]
        assert len(verify_all.stated_values(text)[1]) == 1, m[0]


@pytest.mark.parametrize('text', [
    '**[A217058](https://oeis.org/A217058)(12) = 58**',
    'A217005(19) = w(21; 2^19, 3, 3) = 53',
    '| A217236 | `a(4) = w(6; 2^4, 4, 5)` | **85** |',
    'A217059(9)\n= 75',
    'A217059 a(9) = 75',
    'A217059 `a(9) = 75`'])
def test_all_ways_of_writing_a_value_are_read(text):
    assert verify_all.stated_values(text)[0] == 1
    assert len(verify_all.stated_values(text)[1]) == 1


def test_the_five_theorems_and_the_ends_of_their_proofs_are_read():
    paper = (ROOT / 'PAPER.md').read_text(encoding='utf-8')
    for form in (verify_all.THEOREM, verify_all.TOGETHER):
        places = list(form.finditer(paper))
        assert sorted(int(m['value']) for m in places) == sorted(claim[3] for claim in verify_all.CLAIMS.values())
        for m in places:
            for part in {'index', 'value', 'colours', 'twos'} & set(m.groupdict()):
                start, end = m.span(part)
                text = paper[:start] + str(int(m[part]) + 1) + paper[end:]
                assert len(verify_all.stated_values(text)[1]) == 1, (m[0], part)


def test_the_typeset_paper_gives_the_same_five_values():
    tex = (ROOT / 'paper' / 'main.tex').read_text(encoding='utf-8')
    said = re.findall(r'w\((\d+);\\,\s*2\^\{(\d+)\},(\d),(\d)\)(?:\$ & \$|=)(\d+)', tex)
    said = {tuple(map(int, row)) for row in said}
    five = {(j + 2, j, *targets, n) for targets, _, j, n, *_ in verify_all.CLAIMS.values()}
    older = {(j + 2, j, *targets, n) for targets, published, *_ in verify_all.CLAIMS.values()
             for j, n in enumerate(published)}
    assert five <= said <= five | older


def test_another_index_of_the_same_sequence_is_not_judged():
    assert verify_all.stated_values('A217058(13) = 61') == (0, [])
    assert re.search(r'A217058\(12\) = 57', README)


def test_the_commands_that_check_a_colouring_do_accept_it():
    """The README asks the reader to run these. The files they read were in no check at all."""
    commands = re.findall(r'^python vdw/verify_certificate\.py "([^"]+)" ([\d ]+)$', README, re.M)
    assert len(commands) == 3
    for colouring, numbers in commands:
        file = re.fullmatch(r'\$\(cat (vdw/\S+\.txt)\)', colouring)
        text = (ROOT / file[1]).read_text(encoding='utf-8').strip() if file else colouring
        run = subprocess.run([sys.executable, str(ROOT / 'vdw' / 'verify_certificate.py'), text,
                              *numbers.split()], capture_output=True, text=True)
        assert run.returncode == 0, f'{colouring}: {run.stdout}'
