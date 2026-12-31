import json
import re
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))

import oeis_campaign_watch as watch

# As https://github.com/oeis/oeisdata gave it on 31 December 2026, without the links.
ENTRY = '''%I A217058 #61 Nov 05 2026 23:06:57
%S A217058 18,21,25,29,33,36,40,42,45,48,52,55,57,58,61,63,65,68,70,73,75,77
%N A217058 Van der Waerden numbers w(j+2; t_0,t_1,...,t_{j-1}, 3, 4) with t_0 = t_1 = ... = t_{j-1} = 2.
%Y A217058 Cf. A217005, A217007, A217008, A217059, A217060, A217236, A217237.
%K A217058 nonn,more,hard
%O A217058 0,1
%E A217058 a(12) from _Leo Y. Zhang_, Jul 30 2026
'''


def run(monkeypatch, tmp_path, text, idx=12, val=57, seen=None):
    """main for a few cycles over one target; gives (addresses asked, log, target afterwards)."""
    asked, target = [], tmp_path / 'watch_targets.json'
    target.write_text(json.dumps([{'seq': 'A217058', 'idx': idx, 'val': val, 'live': True, 'approved': False}]))
    if seen:
        (tmp_path / 'watch_versions.json').write_text(json.dumps({'A217058': [seen, 'before']}))
    now = iter(range(0, 10_000_000, 3600))
    monkeypatch.setattr(watch, 'get', lambda url: asked.append(url) or text)
    monkeypatch.setattr(watch, 'LOG', [])
    monkeypatch.setattr(time, 'time', lambda: next(now))
    monkeypatch.setattr(time, 'sleep', lambda s: None)
    monkeypatch.setattr(Path, 'home', lambda: tmp_path)
    monkeypatch.setattr(sys, 'argv', ['watch', '--staging', str(tmp_path), '--max-hours', '3'])
    assert watch.main() == 0
    return asked, '\n'.join(watch.LOG), json.loads(target.read_text())[0]


def test_a_published_term_is_seen_although_later_ones_follow_it(monkeypatch, tmp_path):
    asked, log, target = run(monkeypatch, tmp_path, ENTRY)
    assert target['approved'] and 'A217058 APPROVED: a(12) = 57' in log
    assert (tmp_path / 'A217058 APPROVED - READ ME.txt').exists()
    assert asked == ['https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A217/A217058.seq']


@pytest.mark.parametrize(('idx', 'val'), [(12, 58), (13, 57), (22, 80)])
def test_another_value_is_no_approval(monkeypatch, tmp_path, idx, val):
    _, log, target = run(monkeypatch, tmp_path, ENTRY, idx, val)
    assert not target['approved'] and 'APPROVED' not in log


def test_a_new_revision_is_reported(monkeypatch, tmp_path):
    assert 'ENTRY CHANGED: revision #61 of Nov 05 2026' in run(monkeypatch, tmp_path, ENTRY, val=58, seen=60)[1]
    assert 'ENTRY CHANGED' not in run(monkeypatch, tmp_path, ENTRY, val=58, seen=61)[1]


@pytest.mark.parametrize('text', [None, '', '404: Not Found', ENTRY.replace('A217058', 'A217059'), ENTRY.replace('%O', '%o'), ENTRY.replace('%S', '%s')])
def test_an_answer_that_is_no_entry_changes_nothing(monkeypatch, tmp_path, text):
    _, log, target = run(monkeypatch, tmp_path, text, seen=61)
    assert not target['approved'] and 'CHANGED' not in log
    assert json.loads((tmp_path / 'watch_versions.json').read_text())['A217058'][0] == 61


def test_the_index_counts_from_the_offset():
    text = '%I A000001 #5 Jan 01 2026 00:00:00\n%S A000001 1,2,\n%T A000001 3,4\n%O A000001 -1,2\n'
    assert watch.read_entry('A000001', text) == (5, 'Jan 01 2026 00:00:00', {-1: 1, 0: 2, 1: 3, 2: 4})


def test_it_says_who_it_is():
    assert watch.UA['User-Agent'].startswith('MathRecords')


def test_no_program_here_asks_oeis_org():
    """Its robots.txt closes /search, /draft and /history to programs. Only the page of an entry may be named, as a link
    for a person; what a program reads comes from the export."""
    root = Path(__file__).resolve().parents[1]
    programs = [p for kind in ('*.py', '*.sh', '*.yml') for p in root.rglob(kind) if p != Path(__file__).resolve()]
    assert root / 'tools' / 'oeis_campaign_watch.py' in programs
    other = re.compile(r'//(?:www\.)?oeis\.org(?!/(?:A\d{6}|\{seq\})(?!/))')
    assert [p.name for p in programs if other.search(p.read_text(encoding='utf-8'))] == []
