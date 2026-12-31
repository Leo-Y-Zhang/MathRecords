"""Wherever the documents state a term of the five sequences, it has to be the recorded one.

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
TEXTS = {'README.md': README,
         'PAPER.md': (ROOT / 'PAPER.md').read_text(encoding='utf-8'),
         'paper/main.tex': verify_all.plain((ROOT / 'paper' / 'main.tex').read_text(encoding='utf-8'))}


@pytest.mark.parametrize('doc,fewest', [('README.md', 40), ('PAPER.md', 35), ('paper/main.tex', 50)])
def test_the_documents_state_only_recorded_terms(doc, fewest):
    found, wrong = verify_all.stated_values(TEXTS[doc])
    assert wrong == []
    assert found >= fewest


@pytest.mark.parametrize('doc', TEXTS)
def test_a_wrong_number_is_noticed_wherever_it_stands(doc):
    """In each statement in turn the value, the index or a count is raised by one. An index that a sentence leaves to the
    text around it can be true of another of the five sequences, so there only the value is changed."""
    text = TEXTS[doc]
    for m, *_ in verify_all.statements(text):
        parts = ['value'] if m.re is verify_all.BARE else ['value', 'index', 'colours', 'twos']
        for part in parts:
            if m.groupdict().get(part):
                start, end = m.span(part)
                changed = text[:start] + str(int(m[part]) + 1) + text[end:]
                assert verify_all.stated_values(changed)[1], (m[0], part)


def test_every_family_is_stated_in_every_document():
    for doc, text in TEXTS.items():
        for seq, (_, _, j, *_) in verify_all.CLAIMS.items():
            assert any(seqs == [seq] and index == j for _, index, seqs, _ in verify_all.statements(text)), (doc, seq)


@pytest.mark.parametrize('text', [
    '**[A217058](https://oeis.org/A217058)(12) = 58**',
    'A217005(19) = w(21; 2^19, 3, 3) = 53',
    '| A217236 | `a(4) = w(6; 2^4, 4, 5)` | **85** |',
    'A217059(9)\n= 75',
    'A217059 a(9) = 75',
    'A217059 `a(9) = 75`',
    'A217059(8) = 74',
    'A217058(13) = 57',
    'A217058(40) = 99',
    '`a(11) = w(13; 2^11, 3, 4) = 56`',
    'w(14;2^12,3,4)=58',
    'the published `a(6) = 41`',
    'the published `a(18)=61`',
    'a(6)=67 \\to a(7)=69',
    'A217058(6) = 67',
    '- a(12) = 58',
    'A217058: a(12) = 58',
    'A217059: a(9) = 75',
    'A217058, a(6) = 67'])
def test_a_wrong_statement_is_named_in_each_form(text):
    found, wrong = verify_all.stated_values(text)
    assert found >= 1
    assert wrong


@pytest.mark.parametrize('text', [
    'a(11) = w(13; 2^11, 3, 4) = 55',
    'A217058(13) = 58',
    'a(12) = w(14; 2^12, 3, 4) = 57. Together, `a(12) = 57`',
    'the published `a(6) = 40`',
    '`a(9) - a(8) = 4`',
    'a(9)-a(8)=4',
    '`a(12) \u2212 a(11) = 2`',
    'A000045 a(12) = 144',
    'A000045: a(12) = 144',
    'A217058: a(12) = 57',
    'A000045(12) = 144'])
def test_a_true_sentence_is_not_refused(text):
    assert verify_all.stated_values(text)[1] == []


def test_the_end_of_a_proof_belongs_to_the_theorem_before_it():
    text = 'a(12) = w(14; 2^12, 3, 4) = 57 ... Together, `a(7) = 68`.'
    assert verify_all.stated_values(text)[1] == ['Together, `a(7) = 68`']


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
