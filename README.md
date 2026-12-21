# MathRecords

Extending tracked combinatorial records by computation, in a form where nobody
has to take the computation's word for it.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/mathrecords-dark.svg">
  <img alt="Five rows of coloured cells: the lower-bound certificates for A217058, A217005, A217007, A217059 and A217236" src="docs/media/mathrecords-light.svg" width="100%">
</picture>

<sub>Drawn from the certificate files in [`vdw/`](vdw), each re-checked against its definition when the figure was made.</sub>

Five terms, in five different families of mixed van der Waerden numbers whose
OEIS lists had stood since 2012 or 2013, are derived here independently:
**[A217058](https://oeis.org/A217058)(12) = 57**,
**[A217005](https://oeis.org/A217005)(19) = 52**,
**[A217007](https://oeis.org/A217007)(7) = 68**,
**[A217236](https://oeis.org/A217236)(4) = 84** and
**[A217059](https://oeis.org/A217059)(9) = 74**. Each ships a certificate you
can check without running a solver.

**None of the five was computed here first.** Four appear among the 55 new
values in Marek Ochocki's preprint of June 2026, and A217005(19) = 52 was
published by S. Karki in 2024. Both predate every submission from this
repository. What this repository adds is a second derivation by a different
method, with every upper bound reduced to proofs a machine can check. See
[Prior computation](#prior-computation).

The fifth was withheld for nearly two weeks, and the reason is worth keeping. A217059
a(9) = 74 was computed and cross-checked alongside the others, but the family
gate that reproduces the published a(8) = 70 as an independent check on the
method was started and killed without a verdict, so the term sat on disk marked
withheld rather than claimed. The gate was run to completion on 2026-08-11 and
passed: SAT at n = 69 with a verified witness, UNSAT at n = 70, both at j = 8,
978.8 s for the pair (`vdw/validate_gate59.json`). A verification step that was
defined and then not finished does not get waived retroactively because the
answer looks right.

**The paper.** [*Five mixed van der Waerden numbers, with machine-checked
upper bounds*](paper/main.pdf) -- 17 pages -- is the write-up: the encoding, the
certificates, and the cube-and-conquer refutations. **All five upper bounds had
DRAT proofs generated and checked**: 23,851 per-cube DRAT proofs in total, every
one replayed to `s VERIFIED` by drat-trim, each family with a composition proof
that its cube set covers the whole assignment tree. Passing per-cube proofs are
deleted after checking by `vdw/cube_certify.py`; the verification records are stored.
See [Reproducing](#reproducing) to regenerate them. [LaTeX source](paper/main.tex).

The equal-target families were the hard ones and are worth a sentence. The cube
generator dropped colour-permutation images, which is sound when you are
*searching* -- some other prefix is the image -- but is not a *refutation*, so
the per-cube proofs never covered those branches and `[3,3]` and `[4,4]` could
not be certified at all. Taking colour symmetry out of the cube set fixes it.
Measured, not argued: the cube sets are byte-identical with and without it for
`[3,4]`, `[4,5]` and `[3,5]`, and exactly double for `[3,3]` and `[4,4]`.

---

## The problem

For colour targets `t_1..t_r` and a budget of `j` *wildcards*,

```
w(j+r; 2^j, t_1..t_r) = 1 + max{ n : [1,n] can be split into j singleton
                                 classes and r colour classes, where colour
                                 class i contains no t_i-term arithmetic
                                 progression }
```

The `2^j` is `j` colours whose target is 2 — a class with target 2 can hold at
most one element, which is why they behave as wildcards.

`A217058(j) = w(j+2; 2^j, 3, 4)`: one colour must avoid 3-term APs, the other
must avoid 4-term APs. Published terms, offset 0:

```
a(0..11) = 18, 21, 25, 29, 33, 36, 40, 42, 45, 48, 52, 55
```

Establishing the next term `a(12)` needs two independent halves:

| half | claim | how it is checked |
|---|---|---|
| **lower bound** | a valid colouring of `[1, a(12)−1]` exists | a certificate — check it yourself, no solver involved |
| **upper bound** | *no* valid colouring of `[1, a(12)]` exists | a SAT refutation — this is the half that needs auditing |

## Verifying a lower bound yourself

The certificate is a string over `{., 1, 2}`: `.` is a wildcard, `1` and `2`
are the two real colours. `verify_certificate.py` depends on nothing but the
standard library and never touches a SAT solver — it just reads the string and
applies the definition.

```bash
python vdw/verify_certificate.py "$(cat vdw/cert_n56.txt)" 12 3 4
python vdw/verify_certificate.py --selftest     # controls, incl. negative ones
```

## Why the upper bound is believable

"No colouring exists" asserts an *absence*, so it is only as good as the claim
that the CNF handed to the solver really is the problem. Five
guards:

1. **`encoding_audit.py` — the CNF was checked exhaustively against the
   definition on 11 finite cases.** On instances small enough to enumerate exhaustively, the set of colourings satisfying the
   CNF is compared with the set a direct transcription of the definition
   accepts. Equal both ways on all 11 cases across 6 target shapes — one for
   every family claimed here: nothing invented, nothing lost.
2. **Symmetry breaking never loses an orbit.** The same audit checks that every
   orbit of the symmetry group (generated by the reversal `i ↦ n+1−i` and by
   swaps of equal-target colours) keeps at least one representative. Losing one
   is exactly how a satisfiable instance gets reported UNSAT. Zero lost.
3. **`vdw_validate.py` — the engine reproduces what is already known.** For a
   published `a(j) = w`, it must find a verified witness at `w−1` *and* refute
   `w`. 34/34 published values across eight families, re-run on every push.
4. **`cross_check.py` — re-derivation through a separate script.** It uses
   `vdw/vdw2.py` without reversal symmetry, but reuses the same CaDiCaL solver
   setup and a duplicated encoding; equal-target colour symmetry is still used.
5. **`scale_test.py` — the wildcard budget at exact scale.** The exhaustive
   audit reaches only small instances, so the totalizer is tested directly at
   `n = 55..58`, `j = 12`, from both sides: 240 at-limit assignments accepted,
   240 over-limit rejected, and forcing 13 wildcards inside the full formula
   is correctly UNSAT.

Plus a structural rule in the runner: **UNSAT is reported only when every cube
has returned an explicit verdict.** A worker killed by the OS raises; it is
never silently read as "no solutions in this branch". Three earlier runs died
to exactly that class of failure.

## Layout

```
vdw/vdw4.py               engine: encoding, reversal symmetry, cube-and-conquer
vdw/vdw_probe.py          decide one instance, durably, with its own log
vdw/vdw_sat.py            randomised-restart portfolio for the satisfiable half
vdw/vdw_run.py            resumable driver + crash-honest parallel solve
vdw/encoding_audit.py     checks the CNF against the definition on 11 finite cases
vdw/vdw_validate.py       replays published values through the engine
vdw/verify_certificate.py standalone checker, stdlib only, trusts nothing
vdw/cross_check.py        separate script reusing the solver setup and encoding
vdw/vdw2.py               earlier engine, kept as the cross-check's second opinion
maxvol/                   closed thread, kept for the record; nothing below
                          depends on it
```

## Reproducing

Needs **Python 3.13**, which is what CI runs, and one third-party package. There
is nothing to build and nothing to install from this repository: it is a set of
scripts and evidence files, not a package.

```bash
pip install python-sat==1.9.dev7
python verify_all.py
```

That second line is the whole thing. It re-checks every claim in this repository
against the evidence committed beside it and prints `EVERY CLAIM IN THIS
REPOSITORY IS SUPPORTED BY EVIDENCE ON DISK` only if all of them hold; anything
else means do not believe the numbers below. From a bare clone it is **141
passed, 0 failed, 25 skipped**; `python verify_all.py --fast` drops the two
re-executed audits and the per-cube re-proofs for 139 passed, 17 skipped. With
`kissat` and `drat-trim` present nothing skips: 171 passed.
`.github/workflows/ci.yml` runs the full gate on every push twice: the `gate`
job on a bare runner, after `python scrub_paths.py --check`, and the `drat` job
with both binaries built from pinned source.

The version is pinned because the audits re-derive results through that solver,
and a gate whose verdict depends on the day it runs is not a gate. CaDiCaL ships
inside `python-sat`, so no solver has to be installed separately. Note that
pysat's `Kissat404` hard-crashes the interpreter on this platform — a native
abort with no Python exception — so it is excluded.

Two kinds of check skip rather than fail when what they need is absent. The
DRAT replays are each marked `[SKIPPED]` where they would have run, with the
skipped count folded into the final tally line
(`N passed, 0 failed, K skipped`) rather than only appearing inside a section
nobody has to read; the staging-folder sections say so in their own heading
and are not counted. The DRAT replays want the
`kissat` and `drat-trim` binaries, found on `PATH`, through `KISSAT` /
`DRAT_TRIM`, or by flag — `vdw/DRAT.md` builds both without administrator
rights and explains the Windows text-mode trap that silently truncates a proof.
Neither ships as an apt or cargo package, so the `drat` job in
`.github/workflows/ci.yml` builds both from pinned upstream source (on Linux
that is just `cc -O2 -o drat-trim drat-trim.c` for drat-trim and kissat's own
`./configure && make`) and runs `python verify_all.py --require-drat`, under
which a missing tool is a failure rather than a skip. The staging-folder
sections want a local `OEIS-upload` directory, which is a one-person workbench,
deliberately never committed, and absent on a CI runner by design. Everything
else runs from a bare clone, **including `cube_certify.py`'s own verdict
logic** (`vdw cube_certify --selftest`, standalone below): kissat/drat-trim
being absent used to mean `cube_certify.py` was imported by nothing in this
gate at all, so a broken verdict there was as invisible as a broken verdict in
code that had been deleted. The selftest calls `certify_cube` and `parse_cube`
directly with the two external tools stood in for (their real DRAT
proof-checking is exactly the thing the paragraph above is about) and checks
that a genuine proof is ACCEPTED and one corrupted by the file's own
`--negctl-truncate` control is REJECTED.

**The cube-level certificates behind the five upper bounds are checked from a
bare clone too.** For each new term the gate reads the committed per-cube
records (`vdw/cube_run_*/results.jsonl`) strictly — every cube VERIFIED, one
record each — and re-runs the composition argument, `vdw/cube_exhaustive.py`,
over exactly those cubes against the formula it builds itself: every branch of
the assignment tree must be a cube or refuted by a clause of that formula, and
every cube's record must carry that formula's SHA-256. The committed
`exhaustive_cert.json`, the 23,851 total above and the paper's certification
table are then compared with the re-walk. None of that needs a solver. With
`drat-trim` present each composition proof is also replayed, and with `kissat`
as well a full run re-proves one recorded cube per family from scratch, the
cheapest spending at most two wildcards. That is a spot-check of the pipeline,
not a replay of the 23,851 proofs, which would take some 180 CPU-hours.

To regenerate the per-cube proofs, install `kissat` and `drat-trim` as described
in [vdw/DRAT.md](vdw/DRAT.md), then run
`python vdw/cube_certify.py --n N --j J --targets T1 T2 --k 8 --run-dir NEW_DIR`
with the upper bound `N`, wildcard budget `J` and targets from the Results table,
and a fresh `NEW_DIR` so existing VERIFIED records cannot cause cubes to be skipped.
The command generates and checks each proof, then deletes passing proofs.

The individual pieces, if you want them one at a time rather than through the
gate:

```bash
python vdw/encoding_audit.py                     # ~2 min
python vdw/vdw_validate.py quick Cadical195      # published values, ~5 min
python vdw/vdw_probe.py 57 12 3 4 --workers 8    # the upper bound, ~1-2 h
```

Worker count is deliberately capped well below the logical core count: each
CaDiCaL grows an unbounded learned-clause database, and oversubscribing this
machine exhausted RAM and orphaned worker processes that outlived their parent
by hours.

## Results

Five terms, in five different families, each one past an OEIS list that had
stood since 2012, or since March 2013 for A217059:

| sequence | term | value | in the OEIS before | first computed by |
|---|---|---|---|---|
| A217058 | `a(12) = w(14; 2^12, 3, 4)` | **57** | 12 terms | Ochocki, 2026 |
| A217005 | `a(19) = w(21; 2^19, 3, 3)` | **52** | 19 terms | Karki, 2024 |
| A217007 | `a(7) = w(9; 2^7, 4, 4)` | **68** | 7 terms | Ochocki, 2026 |
| A217059 | `a(9) = w(11; 2^9, 3, 5)` | **74** | 9 terms | Ochocki, 2026 |
| A217236 | `a(4) = w(6; 2^4, 4, 5)` | **84** | 4 terms | Ochocki, 2026 |

```
A217058:  18, 21, 25, 29, 33, 36, 40, 42, 45, 48, 52, 55, 57
A217005:  9, 14, 17, 20, 21, 24, 25, 28, 31, 33, 35, 37, 39, 42, 44, 46, 48, 50, 51, 52
A217007:  35, 40, 53, 54, 56, 66, 67, 68
A217059:  22, 32, 43, 44, 50, 55, 61, 65, 70, 74
A217236:  55, 71, 75, 79, 84
```

Those are the sequences up to the terms derived here. The OEIS entries now go
further, with later terms added by Marek Ochocki; see
[Prior computation](#prior-computation).

## Prior computation

Novelty for all five was checked against the live OEIS API, not against the
literature, and that was not enough. An OEIS entry with no new terms means
nobody submitted any, not that nobody computed any.

- **Marek Ochocki**, *Computing Off-Diagonal Van der Waerden Numbers: Improved
  Algorithm and New Exact Values*, Zenodo preprint, v1 6 June 2026, v2 10 June
  2026, [doi:10.5281/zenodo.20572598](https://doi.org/10.5281/zenodo.20572598).
  Table 1 lists A217058(12) = 57, A217007(7) = 68, A217059(9) = 74 and
  A217236(4) = 84 among 55 new values, found by a backtracking search with
  pruning. It was posted weeks before the first of these was submitted to the
  OEIS from here.
- **S. Karki**, *A New van der Waerden Number*, U(t)-Mathazine **9** (2024),
  34–39, gives A217005(19) = w(21; 2^19, 3, 3) = 52. Ochocki lists it among
  known values (Table 2). It is cited here as he cites it; it has not been
  read here.

All five agree with the values derived here. Ochocki's four printed colourings
pass `vdw/verify_certificate.py`. His tables also go well past this repository
in the same families: A217058 to a(21), A217005 to a(33), A217007 to a(11),
A217059 to a(17) and A217236 to a(6). He has since added all of those terms to
the OEIS himself, 37 in total, credited to him in each entry's EXTENSIONS
lines: A217005 a(20)-a(33) dated 16 October 2026, A217058 a(13)-a(21),
A217007 a(8)-a(11) and A217059 a(10)-a(17) dated 5 November, and A217236
a(5)-a(6) dated 10 November.

The b-files committed here match the OEIS, so they carry his terms after the
five derived here. They are his, not this repository's: nothing here derives
or checks them. [`oeis_provenance.json`](oeis_provenance.json) records each one
with its value, the EXTENSIONS line that credits it and the OEIS revision that
approved it, as read from the OEIS on 23 November 2026, and `verify_all.py`
accepts a b-file only if it is the claimed sequence followed by exactly those
recorded terms.

What remains this repository's is the second derivation and the standard of
proof. Ochocki's lower bounds are printed colourings, as here. His upper bounds
rest on the exhaustive search itself: his checker confirms that each colouring
is valid and that no single further position can be added, which does not by
itself exclude a longer colouring. Here DRAT proofs for every upper bound were
generated and checked with drat-trim, then passing per-cube proofs were deleted
as described in [Reproducing](#reproducing). Each of the five values now has two independent
derivations, by different methods, and one machine-checked proof.

### A217058(12) = 57

**Lower bound.** This colouring of `[1,56]` uses exactly 12 wildcards, has no
3-term AP in colour 1 and no 4-term AP in colour 2, so `a(12) > 56`:

```
2.21221212.12.22211.112.2221.222.2.1..12221211212..22212
```

Check it yourself in milliseconds, trusting none of this code:

```bash
python vdw/verify_certificate.py "2.21221212.12.22211.112.2221.222.2.1..12221211212..22212" 12 3 4
```

**Upper bound.** `n=57` with `j=12` is unsatisfiable, established three times
over in three symmetry configurations:

| encoding | solver | cubes | verdict | time |
|---|---|---|---|---|
| vdw4, reversal symmetry **on** | CaDiCaL 1.9.5 | k=4 | UNSAT | 6257 s |
| vdw2, **no reversal symmetry** (equal-target colour symmetry retained) | CaDiCaL 1.9.5 | k=4 | UNSAT | 8037 s |
| vdw4, reversal symmetry **off** | CaDiCaL 1.9.5 | k=4 | UNSAT | 8317 s |

The middle row is the one that matters: for these distinct targets, colour
symmetry is inactive and it searches the full unreduced space, so it cannot
inherit an error from the reversal lex-leader constraint that is the only new
mathematics in the engine. Separately, a randomised-restart portfolio spent
8 rounds × 5 seeds × 3M conflicts hunting a witness at `n=57` and found none.

These runs do not check the encoding. All three build the formula the same way —
same AP enumeration, same exactly-one blocks, same totalizer call, same CaDiCaL
through pysat — so an error there would survive all three. They differ only in
which symmetry-breaking constraints are active, which is what they test. The
encoding is checked separately against the definition (`vdw/encoding_audit.py`).

The step from `a(11) = 55` is **+2**. That is not anomalous — `+2` already
occurs in the published sequence at `a(6) = 40 → a(7) = 42`.

### A217005(19) = 52

Both colour classes must avoid 3-term APs. **Lower bound** — this colouring of
`[1,51]` uses exactly 19 wildcards with no 3-term AP in either class:

```
..11.1122.2211.1122.22.........11.1122.2211.1122.22
```

**Upper bound** — `n=52, j=19` is unsatisfiable, all 36 cubes reporting.

This family exercises a code path the first result never touched: its targets
are *equal*, so the colour-swap symmetry breaker is active, whereas on `[3,4]`
it emits no clauses at all. Its full-scale gate passed first — published
`a(18)=51` reproduced exactly, SAT at `n=50` and UNSAT at `n=51`.

### A217007(7) = 68

Both colour classes must avoid **4**-term APs — the first family here where the
targets are 4 rather than 3, so the AP-enumeration is over a different and much
larger set of progressions. **Lower bound** — this colouring of `[1,67]` uses
exactly 7 wildcards with no 4-term AP in either class:

```
..1112112111.2221221222.1112112111.2221221222.1112112111.2221221222
```

**Upper bound** — `n=68, j=7` is unsatisfiable, 7269 s, all 40 cubes reporting.

Its full-scale gate passed first: published `a(6) = 67` reproduced exactly, SAT
at `n=66` with a verified witness and UNSAT at `n=67`.

**An honest note on the lower bound.** That certificate is the gate's own
`a(6) = 67` colouring with one extra wildcard prepended. Every new term hands
the next one a free lower bound that way — a valid colouring of `[1, a(j)−1]`
plus one more wildcard is a valid colouring of `[1, a(j)]` with `j+1` wildcards
— so `a(7) ≥ 68` was known before any search ran. The solver was given the
instance cold and rediscovered that construction rather than finding a richer
one; it is recorded here as confirmation, not as independent evidence. All the
weight sits on the upper bound.

The step from `a(6) = 67` is **+1**, the smallest possible. That is not
anomalous either: `+1` already occurs twice in the published sequence, at
`a(2) = 53 → a(3) = 54` and at `a(5) = 66 → a(6) = 67`.

### A217059(9) = 74

Colour 1 must avoid 3-term APs, colour 2 must avoid **5**-term APs. **Lower
bound** — this colouring of `[1,73]` uses exactly 9 wildcards:

```
21121222212222.22221122112..2.2222.2222.2122..2211221212222.2222121221122
```

**Upper bound** — `n=74, j=9` is unsatisfiable, 3860 s, all 76 cubes reporting.

**This lower bound was earned, not inherited.** Unlike A217007, the certificate is
not the free append-wildcard construction: the free bound from `a(8) = 70` only
gives `a(9) >= 71`, and it turned out to be **three short**. Explicit witnesses
were found by search at `n = 71`, `72` and `73` in turn, each verified, each
raising the floor. The `n=73` witness came from cube 64 of 76 after 3464 s of
searching — a genuinely independent object rather than a relabelled copy of the
previous term's colouring.

**How the value was cornered.** Climbing one `n` at a time was costing 1000-3500 s
per step and produced no ceiling at all, so the search was bracketed instead: a
probe at `n=75` refuted immediately-above, capping the answer at 75, while the
climb pushed the floor to 74. That left exactly one undecided instance, `n=74`,
and one run settled it. Satisfiability is monotone in `n`, which is what makes
bracketing valid.

The step from `a(8) = 70` is **+4**. The published differences are
`10, 11, 1, 6, 5, 6, 4, 5`, so +4 already occurs at `a(6) = 61 -> a(7) = 65`.

**Cross-checked, like the others.** The refutation at `n=74` was re-derived twice
more in other symmetry configurations: `vdw2`, which carries no
symmetry-breaking constraint at all, returned UNSAT in 3453 s, and the primary
engine with reversal symmetry disabled returned UNSAT in 3460 s. `vdw2` also
found and verified a witness of its own at `n=73` (2416 s). Recorded in
`vdw/crosscheck_a9.json`, `AGREES`. All five terms were refuted in three
symmetry configurations.

### A217236(4) = 84

Colour 1 must avoid **4**-term APs, colour 2 must avoid **5**-term APs — the
largest pair of targets of the five families, over the shortest published list:
four terms. **Lower bound** — this colouring of `[1,83]` uses exactly 4
wildcards:

```
122121221221212221.212121221121222211121.221212222.2222.212211211122221211122212122
```

```bash
python vdw/verify_certificate.py "$(cat vdw/cert_A217236_a4_n83.txt)" 4 4 5
```

**Upper bound** — `n=84, j=4` is unsatisfiable, 7965 s, all 80 cubes reporting.

Its full-scale gate passed first: published `a(3) = 79` reproduced exactly, SAT
at `n=78` with a verified witness and UNSAT at `n=79`.

**This lower bound was earned, not inherited.** The free append-wildcard
construction from `a(3) = 79` only gives `a(4) >= 80`, four short of the truth.
The witness at `n=83` came from cube 52 of 80 after 6470 s of searching and was
verified — an independent object rather than a relabelled copy of the previous
term's colouring.

**How the value was cornered.** Bracketed rather than climbed: a probe at `n=87`
returned UNSAT and capped the answer, `n=83` SAT lifted the floor, `n=85` UNSAT
tightened the cap, and one run at `n=84` closed the remaining gap. Satisfiability
is monotone in `n`, which is what makes bracketing valid.

**Cross-checked, like the others.** The refutation at `n=84` was re-derived twice
more in other symmetry configurations: `vdw2`, which carries no
symmetry-breaking constraint at all, returned UNSAT in 10959 s, and the primary
engine with reversal symmetry disabled returned UNSAT in 16975 s. `vdw2` also
found and verified a witness of its own at `n=83` (9893 s). Recorded in
`vdw/crosscheck_a4.json`, `AGREES`.

The step from `a(3) = 79` is **+5**. The published differences are `16, 4, 4`,
so `+5` is a first for this family; with only four published terms there is no
strong prior either way.

### Evidence summary

| check | result |
|---|---|
| CNF ≡ definition, by exhaustive enumeration | 11/11 cases, both directions |
| symmetry breaking loses an orbit | never — 0, anywhere |
| wildcard budget at `n = 55…58`, `j = 12` | 240 at-limit kept, 240 over-limit rejected |
| published values replayed through the engine | 34/34 across 8 families |
| full-scale gate: `a(11) = 55` reproduced at `j = 11` | both halves |
| full-scale gate: `a(3) = 79` reproduced at `j = 3` | both halves |
| every new term's refutation re-derived through separate scripts sharing the solver setup and encoding | 5/5 AGREE |
| certificate under the standalone verifier | ACCEPTED |

Each `SUBMISSION_*.md` is generated mechanically from the result files — the
number cannot drift from what was computed, and the generator re-runs the
verifier before writing. **All five are now approved and live in the OEIS**:
A217058(12) on 30 July 2026, A217005(19), A217007(7) and A217236(4) on 7 August,
and A217059(9) on 13 August, each credited in the entry's extensions line.
Those lines were written before the prior computations above were known here.
Ochocki has since added his values to the OEIS himself, between 16 October and
10 November 2026, under his own extensions lines, so the entries' credit for
them is his.

The entries themselves are the live state; this paragraph is checked against
them rather than remembered, and the way to check it is to search OEIS for the
author name rather than to list the sequence ids from memory.
