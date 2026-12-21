# Five mixed van der Waerden numbers, independently re-derived

Leo Y. Zhang, August 2026.

**Results.** Five values, established here independently in five different
families whose OEIS lists had stood since 2012 or 2013 — one of them, A217059,
withheld until its family gate had run to completion.

> **Not first determinations.** All five were computed elsewhere first, which
> was not known when this file was written. A217058(12), A217007(7),
> A217059(9) and A217236(4) are among the 55 new values in M. Ochocki,
> *Computing Off-Diagonal Van der Waerden Numbers: Improved Algorithm and New
> Exact Values*, Zenodo preprint, June 2026, doi:10.5281/zenodo.20572598.
> A217005(19) = 52 is S. Karki, *A New van der Waerden Number*,
> U(t)-Mathazine 9 (2024), 34–39, as cited there. Every value agrees with the
> ones below. What this file adds is a second derivation by a different
> method and a machine-checked upper bound for each. The README's "Prior
> computation" section has the detail.

> **Formerly withheld.** A217059 a(9) = 74 was computed and cross-checked
> alongside the others, but the family gate that reproduces the published
> a(8) = 70 as an independent check on the method was started and killed
> without a verdict, so the term was withheld rather than claimed — this file
> said so for as long as that was true. The gate was run to completion on
> 2026-08-11 and passed: SAT at n = 69 with a verified witness using all 8
> wildcards (341.3 s), UNSAT at n = 70 (637.4 s), both at j = 8
> (`vdw/validate_gate59.json`). The term is established; section 10.5 has the
> detail.


| sequence | term | value |
|---|---|---|
| [A217058](https://oeis.org/A217058) | `a(12) = w(14; 2^12, 3, 4)` | **57** |
| [A217005](https://oeis.org/A217005) | `a(19) = w(21; 2^19, 3, 3)` | **52** |
| [A217007](https://oeis.org/A217007) | `a(7) = w(9; 2^7, 4, 4)` | **68** |
| [A217059](https://oeis.org/A217059) | `a(9) = w(11; 2^9, 3, 5)` | **74** |
| [A217236](https://oeis.org/A217236) | `a(4) = w(6; 2^4, 4, 5)` | **84** |

```
A217058:  18, 21, 25, 29, 33, 36, 40, 42, 45, 48, 52, 55, 57
A217005:  9, 14, 17, 20, 21, 24, 25, 28, 31, 33, 35, 37, 39, 42, 44, 46, 48, 50, 51, 52
A217007:  35, 40, 53, 54, 56, 66, 67, 68
A217059:  22, 32, 43, 44, 50, 55, 61, 65, 70, 74
A217236:  55, 71, 75, 79, 84
```

OEIS status: all five are approved and live in their entries — `A217058(12)`
on 30 July 2026, `A217005(19)`, `A217007(7)` and `A217236(4)` on 7 August,
and `A217059(9)` on 13 August — each credited in the entry's extensions line.

Each is established by a pair: an explicit colouring (checkable against the
definition by a program that never invokes a solver) and a machine refutation
one step above it.  Sections 1-7 develop the A217058 case in full; section 8
gives A217005, which follows the same method through a partly different code
path -- its two colour targets are *equal*, so a second symmetry breaker is
active that does nothing at all in the first family.  Section 9 gives A217007,
whose targets are equal *and* both 4, moving the work from 3-term to 4-term
progressions.  Section 10 gives A217059, targets 3 and 5, whose lower bound had
to be found by search rather than inherited.  Section 11 gives A217236, targets
4 and 5 -- the largest instance of the five, and the family that prompted the
encoding audit to be extended to its target pair, which it had not previously
covered.

---

## 1. Definitions

Let `t_1, …, t_r ≥ 2` be integers. A colouring of `{1, …, n}` assigns each
integer to one of `r` classes. It is *valid* for `(t_1, …, t_r)` if class `i`
contains no `t_i`-term arithmetic progression. The van der Waerden number
`w(r; t_1, …, t_r)` is the least `n` for which no valid colouring of `{1, …, n}`
exists; van der Waerden's theorem guarantees it is finite.

A class with target `2` can hold at most one element, since any two integers
form a 2-term AP. Writing `2^j` for `j` such classes, the *mixed* numbers of
interest are

```
w(j + r; 2^j, t_1, …, t_r)
```

and it is convenient to think of the `j` classes of target 2 as a budget of `j`
**wildcards** — positions removed from the problem at a cost of one budget unit
each. Throughout, `.` denotes a wildcard.

**A217058** is the family `a(j) = w(j + 2; 2^j, 3, 4)`: one class must avoid
3-term APs, the other must avoid 4-term APs, and `j` positions may be excused
altogether. Equivalently,

```
a(j) = 1 + max{ n : {1..n} admits a valid colouring using at most j wildcards }
```

## 2. Status before this computation

The published terms are due to Ahmed, who computed the family in *Integers* and
in subsequent work, reaching `w(13; 2^11, 3, 4) = 55`. The OEIS entry was
queried directly on 2026-07-28 and returned

```json
"data": "18,21,25,29,33,36,40,42,45,48,52,55"
```

— twelve terms, offset 0, with an auto-synthesised b-file, i.e. no extension had
been contributed. Ahmed's paper (cited in full at the end) lists the family up to
`w(13; 2^11, 3, 4)` and contains no value for `w(14; 2^12, 3, 4)`.

## 3. The result

**Theorem.** `a(12) = w(14; 2^12, 3, 4) = 57`.

The two halves are established separately.

### 3.1 Lower bound: `a(12) ≥ 57`

The following colouring of `{1, …, 56}` uses exactly 12 wildcards, has no 3-term
AP in class 1 and no 4-term AP in class 2:

```
2.21221212.12.22211.112.2221.222.2.1..12221211212..22212
```

Class 1 occupies 16 positions, class 2 occupies 28, and 12 are wildcards. Since
a valid colouring of `{1,…,56}` exists, `a(12) > 56`.

This is a *certificate*: it is checked directly against the definition in
milliseconds by `vdw/verify_certificate.py`, which uses only the standard
library and never invokes a SAT solver.

### 3.2 Upper bound: `a(12) ≤ 57`

No valid colouring of `{1, …, 57}` with at most 12 wildcards exists. This was
established by translating the question to propositional logic and refuting the
formula (§4), and independently re-established twice (§5.4).

Together, `a(12) = 57`.

### 3.3 Remark on the step size

`a(12) − a(11) = 2`. The published differences are

```
3, 4, 4, 4, 3, 4, 2, 3, 3, 4, 3
```

so a naive extrapolation predicts 58 or 59, and both were refuted before 57 was
reached. A step of 2 is not unprecedented: it already occurs at
`a(6) = 40 → a(7) = 42`. The disagreement with extrapolation was treated as
grounds for additional verification rather than as a curiosity — see §5.

## 4. Method

### 4.1 Encoding

For a given `n` and `j`, introduce Boolean variables `v(i, c)` for
`i ∈ {1..n}` and `c ∈ {0, 1, …, r}`, where `c = 0` means "wildcard".

* exactly one class per position: one clause `⋁_c v(i,c)` and pairwise
  exclusions;
* no monochromatic AP: for each class `c` with target `t_c`, and each `t_c`-term
  AP `A ⊆ {1..n}`, the clause `⋁_{i∈A} ¬v(i,c)`;
* wildcard budget: a totalizer encoding of `∑_i v(i,0) ≤ j`.

The formula is satisfiable exactly when a valid colouring exists, so `a(j)` is
the least `n` whose formula is unsatisfiable.

### 4.2 Monotonicity

If `{1..n}` admits a valid colouring, so does `{1..m}` for every `m < n`:
restrict the colouring: no AP is created by deleting elements, and the wildcard
count cannot increase. Hence satisfiability is monotone decreasing in `n`, and
`a(j)` is the unique threshold. This is why the search probes candidate values
directly instead of climbing from `a(11)`, and why the two halves can be run as
independent concurrent computations.

### 4.3 A free lower bound

`a(j+1) ≥ a(j) + 1`. Given a valid colouring of `{1, …, a(j)−1}` with at most
`j` wildcards, extend it to `{1, …, a(j)}` by making the new final position a
wildcard. It uses at most `j+1` wildcards, and belongs to no class, so it
creates no monochromatic AP. Applied to `a(11) = 55` this gives `a(12) ≥ 56`
immediately, and an explicit certificate for it was produced (§5.3).

### 4.4 Reversal symmetry

The map `i ↦ n+1−i` is an automorphism of the problem: it carries the `t`-term
AP `a, a+d, …, a+(t−1)d` to `n+1−a−(t−1)d, …, n+1−a`, again an AP with the same
common difference; it fixes every class and the wildcard count. Requiring a
colouring to be lexicographically no greater than its own reversal is therefore
a sound lex-leader constraint, and it halves the search space.

A note on what that soundness does and does not extend to: `i -> n+1-i` permutes
*colourings*, which is all a lex-leader needs, but it is **not** an automorphism
of the encoded CNF — the totalizer builds its auxiliary tree over positions in a
fixed left-to-right order, so 86 of 2221 clauses at `n=45, j=8` are not preserved.
That costs nothing here and no published value is affected, but it does rule out
transporting proofs between symmetric cubes by renaming. Measured in
`vdw/SIGMA-EQUIVARIANCE.md`.

This matters more than it might appear. The pre-existing implementation broke
only the symmetry between classes *sharing* a target value. A217058 has targets
`3` and `4`, which differ, so that rule emitted **no clauses at all** and every
search ran with no symmetry breaking whatsoever.

**A 1.55× speedup was claimed here and is withdrawn.** It came from one timed run
per configuration. Permuting the clause order of this same formula, which changes
nothing semantically, moves the conflict count across a 2.26× range (16
permutations, 887,582 to 2,005,413), so a single pair cannot resolve an effect of
that size. Measured over 12 permutations per configuration on the monolithic
path, all 24 runs UNSAT: median 1,386,901 conflicts with reversal symmetry on
against 1,194,370 with it off — ratio 0.861, the opposite direction, two-sided
p = 0.347. Details in `vdw/BENCHMARKING.md`.

The constraint itself is unaffected: the lex-leader argument above is a proof, not
a measurement. This also does not settle the cube-and-conquer path, where the
original number was measured; that was not re-run. What is withdrawn is the
number, not the constraint.

### 4.5 Search organisation

Refutations use cube-and-conquer: branch on all class assignments to the first
`k` positions, discard prefixes that already exceed the wildcard budget or
already contain a monochromatic AP, and solve the residual formulas in parallel.
For `[3,4]`, `k = 4` gives 75 cubes. An earlier version reported `k = 4` at 34.1 s
against `k = 6` at 65.1 s on `n=45, j=8`. That is a 1.91× ratio from a single
wall-clock pair — inside the 2.26× clause-order range above, and wall-clock on a
shared machine besides. `k = 4` is kept as the default, but that comparison does
not establish it.

**UNSAT is reported only when every cube has returned an explicit verdict.** A
worker killed by the operating system raises an error rather than being counted
as an empty branch. Three earlier runs were lost to precisely that class of
failure, and the distinction is the difference between a theorem and a
retraction.

## 5. Verification

The lower bound needs no trust: it is a finite object checked against the
definition. The upper bound asserts the *absence* of an object and is therefore
only as strong as the claim that the formula handed to the solver faithfully
represents the problem. Five independent guards were applied.

### 5.1 The encoding equals the definition

On instances small enough to enumerate exhaustively, the set of colourings
satisfying the CNF was compared against the set accepted by a direct
transcription of the definition that never inspects a clause. They agreed
**exactly, in both directions**, on all 11 cases tested, spanning targets
`[3,4]`, `[3,3]`, `[3,5]`, `[3,3,3]`, `[4,4]` and `[4,5]` — one shape for every
family claimed in this paper. Nothing invented, nothing lost.
(`vdw/encoding_audit.py`)

### 5.2 Symmetry breaking loses nothing

The same audit checks that every orbit of the symmetry group — generated by the
reversal and by swaps of equal-target classes — retains at least one
representative. Losing an orbit is exactly how a satisfiable instance would be
reported unsatisfiable. **Zero orbits were lost in any case tested.** On
distinct-target families, including `[3,4]`, the breaking is additionally
*exactly canonical*: 11539 orbits, 11539 survivors.

### 5.3 The engine reproduces what is already known

* **All twelve published terms of A217058** were re-derived by the same engine
  that produced the thirteenth. For each `a(j) = w`, this means finding a
  verified witness at `n = w−1` *and* refuting `n = w`.
* A further 25 published values across seven other families were reproduced with
  the reversal-symmetry constraint enabled.
* The full-scale gate is `a(11) = 55` at `j = 11`: SAT at `n = 54` with a
  verified witness using all 11 wildcards (1872.5 s), UNSAT at `n = 55`
  (1239.2 s). This is important because every other replayed value tops out at
  `j = 10`; a defect confined to large `j` would have escaped the rest of the
  testing and would have produced exactly the surprising pattern of §3.3.
  It did not exist.
* That witness also yields the explicit `a(12) ≥ 56` certificate of §4.3, which
  the standalone verifier accepts.

### 5.4 The refutation, three ways

`n = 57, j = 12` was refuted in three symmetry configurations:

| encoding | symmetry | solver | cubes | verdict | time |
|---|---|---|---|---|---|
| vdw4 | reversal ON | CaDiCaL 1.9.5 | k=4 | UNSAT | 6257.1 s |
| **vdw2** | **none at all** | CaDiCaL 1.9.5 | k=4 | **UNSAT** | 8036.6 s |
| vdw4 | reversal OFF | CaDiCaL 3.0.0 | k=5 | (not completed) | — |
| vdw4 | reversal OFF | CaDiCaL 1.9.5 | k=4 | **UNSAT** | 8317.4 s |

The second row is the one that matters. `vdw2` imposes no lex-leader constraint
on this family and therefore searches the full unreduced space; it cannot
inherit an error from the reversal-symmetry constraint, which is the only new
mathematics in the engine. It agrees.

These three configurations do not check the encoding. All of them build the
formula the same way: the same AP enumeration, the same exactly-one blocks, the
same `CardEnc.atmost(..., EncType.totalizer)` call, and CaDiCaL reached through
pysat. An error in any of those would survive all three runs. What differs
between them is only which symmetry-breaking constraints are active, so what
they test is the symmetry breaking. The encoding is tested separately, against
the definition, in section 5.1.

The third row was started and stopped after 7.4 hours without finishing — with
twice the workers it was running more than three times longer than the second,
which says the `CaDiCaL 3.0.0` and `k=5` combination is poorly matched to this
family. It is reported here as incomplete rather than omitted. The same
reversal-OFF question was settled later in the configuration that suits this
family — `CaDiCaL 1.9.5` at `k=4`, the fourth row — and it agrees, as does a
second `vdw2` refutation run on that same pass in 7259.8 s
(`vdw/crosscheck_a12.json`, `AGREES: true`).

Separately, a randomised-restart portfolio — 8 rounds × 5 seeds × 3 000 000
conflicts, with initial phases drawn from the class distribution of real
witnesses — hunted for a witness at `n = 57` and found none.

### 5.5 The cardinality constraint at full scale

The exhaustive audit of §5.1 reaches only `n ≤ 12` and `j ≤ 3`, while the target
runs at `j = 12`, and the totalizer's structure grows with the bound. Too
*strong* a cardinality constraint would forbid legal colourings and produce
precisely the kind of false refutation that matters. Tested directly at
`n = 55…58` with `j = 12`, from both sides: 240 assignments at the limit were
accepted and 240 over the limit were rejected, and forcing 13 wildcards inside
the full formula is correctly unsatisfiable. (`vdw/scale_test.py`)

## 6. Reproducing

```bash
# check the certificate - standard library only, no solver
python vdw/verify_certificate.py "2.21221212.12.22211.112.2221.222.2.1..12221211212..22212" 12 3 4
python vdw/verify_certificate.py --selftest      # positive and negative controls

# the audits
python vdw/encoding_audit.py                     # CNF == definition
python vdw/scale_test.py                         # wildcard budget at target scale

# the refutation (~1-2 h on 8 cores)
python vdw/vdw_probe.py 57 12 3 4 --workers 8 --k 4
```

Requires `python-sat`. Note that pysat's `Kissat404` aborts the interpreter on
this platform — a native crash with no Python exception — and is excluded.

Worker counts are capped well below the logical core count deliberately: each
solver grows an unbounded learned-clause database, and oversubscribing an
8-core machine exhausted memory and left orphaned workers running for hours.

## 7. What this is and is not

This is a finite, checkable extension of a tracked sequence by one term. It is
not a structural result: it says nothing about the growth of the family and
provides no new proof technique.

The lower bound is certain in the strongest available sense — a finite object,
verified against the definition by a program sharing no code with the solver.

The upper bound is a machine refutation, and **for this term it has now been
reduced to a formally checked proof object** (2026-08-04). Earlier versions of
this section said it had not; that is what changed.

DRAT certification is implemented and gated (`vdw/drat_certify.py`,
`vdw/DRAT.md`). The refutations behind the *published* rungs `a(0)` to `a(6)` of
this family, and the first rungs of the other four families, are replayed under
`drat-trim` on every full run of `verify_all.py` and come back `s VERIFIED` — with
symmetry breaking switched off, so what is certified is the raw encoding and the
reversal lex-leader argument stays outside the trusted base. The checker was
validated against negative controls first: a proof truncated to half, a proof of
a different formula, and every instance one below a published term, which must
report SAT and does.

**The headline rung is now among them, by the route this section used to
describe as future work.** Cost grows about 2.4x per rung, which puts a
single-shot `n=57, j=12` proof at order 6–17 hours and 30–150 GB. Instead the
search space was split at depth `k=8` into **4,487 cubes** (`vdw/cube_certify.py`):
each cube's refutation was produced with symmetry breaking off and replayed to
`s VERIFIED` under `drat-trim`, and all 4,487 records carry the *same* formula
SHA-256, so they refute one formula rather than several. The largest individual
proof was under 200 MB, against 30–150 GB for the monolithic route.

Exhaustiveness is proved rather than assumed (`vdw/cube_exhaustive.py`). The
checker does not trust the cube generator: it walks the full ternary prefix
tree, and for every prefix *not* in the cube set it exhibits the clause of the
formula that refutes it — for targets 3 and 4 all 662 dropped prefixes are
refuted by a monochromatic-AP clause already present, and no prefix is dropped
by the colour-symmetry rule, which for distinct targets emits nothing at all.
The resulting 3,236 tail lemmas are themselves replayed by `drat-trim` and come
back `s VERIFIED`. So `F` and `F ∪ {¬C : C ∈ cubes}` have identical models, every
cube is refuted, and the empty clause follows.

Fail-closed by construction: a prefix wrongly dropped yields a tail lemma that is
not RUP and `drat-trim` rejects it; a missing cube clause leaves an internal
lemma underivable. Both were observed failing before any positive result was
believed, alongside a truncated proof and a record retagged with a foreign
formula hash.

Note what such a certificate does and does not buy: it guards against a solver
defect, whereas the audits above target an encoding defect, which is by far the
likelier failure and the one that low-level proof checking cannot detect.

The upper bound therefore rests on: an encoding checked equal to the definition
by exhaustion at the scale of section 5.1 (11 cases, `n` = 8 to 12), symmetry
breaking checked to lose no orbit on those same cases, the wildcard budget
tested at exact scale, the whole published sequence reproduced, refutations in
three symmetry configurations — one through an engine that imposes no symmetry
breaking at all, another with the reversal constraint switched off — and now a
replayed proof object for the headline rung itself.

Reproduce it with (both binaries per `vdw/DRAT.md`; about four hours on four
cores, and it is resumable, so an interrupted run continues rather than restarts):

    python vdw/cube_certify.py    --n 57 --j 12 --targets 3 4 --k 8 --workers 4
    python vdw/cube_exhaustive.py --n 57 --j 12 --targets 3 4 --k 8 \
        --cubes vdw/cube_run_n57_j12_k8/results.jsonl

## 8. The second term: A217005(19) = 52

`A217005(j) = w(j+2; 2^j, 3, 3)` -- both colour classes must avoid 3-term
arithmetic progressions.  Published terms (OEIS, offset 0, last extended by
Tanbir Ahmed in December 2012, confirmed live against the OEIS API on
2026-07-29):

```
a(0..18) = 9, 14, 17, 20, 21, 24, 25, 28, 31, 33, 35, 37, 39, 42, 44, 46, 48, 50, 51
```

**Theorem.** `a(19) = w(21; 2^19, 3, 3) = 52`.

**Lower bound.** This colouring of `[1,51]` uses exactly 19 wildcards and
contains no 3-term AP in either colour class, so `a(19) > 51`:

```
..11.1122.2211.1122.22.........11.1122.2211.1122.22
```

ACCEPTED by `vdw/verify_certificate.py` and independently by both engines'
internal checkers.  Found in 1520.1 s.

**Upper bound.** `n = 52, j = 19` is unsatisfiable -- 4507.0 s,
all 36 cubes reporting an explicit verdict.

Together, `a(19) = 52`.

### 8.1 Why this is not merely the first computation repeated

The targets here are **equal**.  That switches on the colour-swap symmetry
breaker, which emits no clauses whatsoever on A217058's `[3,4]`, so this result
exercises a code path the first one never touched.  The encoding audit covers
exactly this case: on equal-target families the two breakers together are sound
but *not* canonical -- they retain two representatives per orbit rather than one,
because composing two independent lex-leader constraints does not canonicalise
the group they generate.  That costs time and cannot cost correctness, and the
audit confirms zero orbits are lost.

### 8.2 Validation

The full-scale gate passed before the extension was claimed: published
`a(18) = 51` was reproduced exactly -- SAT at `n = 50` with a verified witness
and UNSAT at `n = 51`, both at `j = 18`, in 3469.4 s.  The free lower bound of
section 4.3 gives `a(19) >= 52` independently of any solver, so the refutation
at `n = 52` is the only computational input to the value.

### 8.3 An observation, not a claim

The witness found is strikingly structured rather than random-looking: the
segment `11.1122.2211.1122.22` appears twice, separated by a block of nine
consecutive wildcards.  Whether the extremal colourings of this family are
genuinely periodic is not something a single example can settle, and no claim is
made here -- it is recorded because it is the sort of thing worth looking at if
anyone pursues the family further.

## 9. The third term: A217007(7) = 68

`A217007(j) = w(j+2; 2^j, 4, 4)` -- both colour classes must avoid **4**-term
arithmetic progressions.  Published terms (OEIS, offset 0, keyword `hard`,
confirmed live against the OEIS API on 2026-07-29):

```
a(0..6) = 35, 40, 53, 54, 56, 66, 67
```

**Theorem.** `a(7) = w(9; 2^7, 4, 4) = 68`.

**Lower bound.** This colouring of `[1,67]` uses exactly 7 wildcards and
contains no 4-term AP in either colour class, so `a(7) > 67`:

```
..1112112111.2221221222.1112112111.2221221222.1112112111.2221221222
```

ACCEPTED by `vdw/verify_certificate.py`, which reports
`w(7+2; 2,2,2,2,2,2,2,4,4) >= 68`.  Found in 106.7 s, cube 4/40.

**Upper bound.** `n = 68, j = 7` is unsatisfiable -- 7269.0 s, all 40 cubes
reporting an explicit verdict.

Together, `a(7) = 68`.

### 9.1 What is new about this case

The two preceding results both had a colour target of 3.  Here both targets are
4, which changes the object being enumerated rather than merely its size: the
clause set is generated from 4-term progressions in both classes, and the number
of `t`-term APs in `[1,n]` falls as `t` grows, so the formula is *sparser* while
the space of valid colourings is correspondingly larger.  That shows up directly
in the shape of the answer -- the published values reach 67 at `j = 6`, where
A217005 needs `j = 18` to reach a comparable magnitude.

The targets are also equal, so as in section 8 the colour-swap breaker is live
alongside the reversal one.  Cube-and-conquer at `k = 4` yields 40 cubes for
`[4,4]`, against 75 for `[3,4]` and 36 for `[3,3]`.

The encoding audit of section 5.1 already covered `[4,4]` among its target
shapes, so the CNF-equals-definition and no-orbit-lost checks cover this
family's shape without extension — at that section's scale, not at `n = 68`.

### 9.2 Validation

The full-scale gate passed before the extension was claimed:
published `a(6) = 67` was reproduced exactly -- SAT at `n = 66` with a verified
witness using all 6 wildcards and UNSAT at `n = 67`, both at `j = 6`, 1032.1 s
for the pair.  A separate family survey had independently refuted `n = 67` at
`j = 6` in 225.5 s before the gate was written.

### 9.3 Two honest qualifications, one since discharged

**The lower bound is the free one.**  Section 4.3's construction applied to
`a(6) = 67` gives `a(7) >= 68` with no solver at all, and the certificate above
is precisely that: the gate's `a(6)` colouring with one further wildcard
prepended.  The solver was given `n = 67, j = 7` cold and returned that same
construction rather than a structurally different witness.  It is reported as a
verified confirmation, not as independent evidence, and the entire computational
weight of the theorem sits on the refutation at `n = 68`.

**The refutation has since been cross-checked.**  This paragraph formerly
recorded that the refutation had been established once rather than three times,
and that a `vdw2` cross-check at `n = 68, j = 7` was the obvious next thing to
run.  It was run and it agrees: `vdw2`, which carries no reversal-symmetry
constraint at all -- on this equal-target family it breaks only the colour swap
-- refuted the instance in 7375.6 s, and the primary engine with reversal
symmetry switched off refuted it in 7285.2 s
(`vdw/crosscheck_a7.json`, `AGREES: true`).  Beneath that sits the shared
machinery that applied from the start -- an encoding audited against the
definition on this very target shape, symmetry breaking checked to lose no orbit
on the same small cases, the crash-honest rule that every cube must report
explicitly (all 40 did), and a
full-scale gate in this family at the adjacent index.

### 9.4 An observation, not a claim

As with A217005, the witness is conspicuously periodic: the block
`1112112111.2221221222` repeats three times, separated by single wildcards, and
the two colour classes are exact complements of one another under `1 <-> 2`.
Since the certificate is inherited from the `a(6)` gate rather than found
independently, this says something about that colouring rather than about
extremal colourings of the family in general.  Recorded, as before, only because
it is the sort of structure worth examining if anyone takes the family further.

## 10. The fourth term: A217059(9) = 74

`A217059(j) = w(j+2; 2^j, 3, 5)` -- colour 1 must avoid 3-term arithmetic
progressions, colour 2 must avoid **5**-term ones. Published terms (OEIS, offset
0, keyword `hard`, confirmed live against the OEIS API on 2026-07-29):

```
a(0..8) = 22, 32, 43, 44, 50, 55, 61, 65, 70
```

**Theorem.** `a(9) = w(11; 2^9, 3, 5) = 74`.

**Lower bound.** This colouring of `[1,73]` uses exactly 9 wildcards, with no
3-term AP in colour 1 and no 5-term AP in colour 2, so `a(9) > 73`:

```
21121222212222.22221122112..2.2222.2222.2122..2211221212222.2222121221122
```

ACCEPTED by `vdw/verify_certificate.py`, which reports `>= 74`. Found in 3464 s,
cube 64 of 76.

**Upper bound.** `n = 74, j = 9` is unsatisfiable -- 3859.9 s, all 76 cubes
reporting an explicit verdict.

Together, `a(9) = 74`.

### 10.1 The free bound was three short, so the witness is real work

Section 4.3's construction gives `a(9) >= 71` for nothing. That is where A217007's
certificate came from, and it is worth being clear that this one is different:
`n = 71`, `72` and `73` each turned out to be **satisfiable**, so the free bound
was three below the truth. Explicit witnesses were found by search at each of
those values and verified in turn, and the `n=73` colouring above is an
independent object rather than a relabelled copy of `a(8)`'s.

A satisfiable answer to a probe launched expecting a refutation is easy to discard
as a failed run. It is not: SAT at `n` raises the floor to `n+1`, and three of them
did most of the work of locating this term.

### 10.2 Bracketing beat climbing

Walking `n` upward cost 974-3464 s per step and yielded no upper bound, so the
remaining interval was attacked from both ends at once: one probe at `n=75`
refuted, capping the value at 75, while the climb had raised the floor to 74. That
left a single undecided instance. Monotonicity (section 4.2) is what licenses
this -- any UNSAT caps the answer and any SAT raises the floor, so two probes at
opposite ends bound it far faster than a sequential climb.

`[3,5]` at `k=4` yields **76** cubes, against 75 for `[3,4]`, 40 for `[4,4]` and
36 for `[3,3]`.

### 10.3 Step size

`a(9) - a(8) = 4`. The published differences are

```
10, 11, 1, 6, 5, 6, 4, 5
```

so +4 is unremarkable here -- it already occurs at `a(6) = 61 -> a(7) = 65`. Note
the family's differences are erratic (an 11 and a 1 sit adjacent), which is
precisely why the free lower bound was a poor predictor and why the value had to
be cornered rather than extrapolated.

### 10.4 Cross-checked since

This section formerly recorded that the refutation had been established only once
and that a `vdw2` cross-check at `n=74, j=9` was outstanding. That cross-check has
since been run and **agrees** (`vdw/crosscheck_a9.json`), as have the verdict files
for every other term in this paper. All five refutations therefore rest on more
than the primary engine alone, on top of the shared machinery that always applied:
an encoding audited against the definition on this target shape, symmetry breaking
checked to lose no orbit on the same small cases, the crash-honest rule that every
cube must report explicitly (all 76 did), and the family's own validation gate.

### 10.5 The family gate, and why this term waited

This family's gate has a history the other four do not. It was started and
killed without a verdict, and for as long as that was true this term was
withheld: excluded from the submission pack, marked withheld in this file, and
kept out of the paper. The discipline is that reproducing the published
adjacent term — here `a(8) = 70` — must run to completion before an extension
is claimed, and a gate that was defined and then not finished does not get
waived retroactively because the answer looks right.

The gate was run to completion on 2026-08-11 and passed: published `a(8) = 70`
reproduced exactly — SAT at `n = 69` with a verified witness using all 8
wildcards (341.3 s) and UNSAT at `n = 70` (637.4 s), both at `j = 8`, 978.8 s
for the pair. (`vdw/validate_gate59.json`, `logs/validate_gate59.log`)

## 11. The fifth term: A217236(4) = 84

`A217236(j) = w(j+2; 2^j, 4, 5)` -- colour 1 must avoid **4**-term arithmetic
progressions, colour 2 must avoid **5**-term ones. Published terms (OEIS, offset
0, keyword `hard`, contributed by Tanbir Ahmed in September 2012 and confirmed
live against the OEIS API on 2026-07-29):

```
a(0..3) = 55, 71, 75, 79
```

Four terms is the shortest published list of the five families here, and `j = 4`
the smallest wildcard budget, but `n` is the largest: the refuted instance is
`[1,84]`.

**Theorem.** `a(4) = w(6; 2^4, 4, 5) = 84`.

**Lower bound.** This colouring of `[1,83]` uses exactly 4 wildcards, with no
4-term AP in colour 1 and no 5-term AP in colour 2, so `a(4) > 83`:

```
122121221221212221.212121221121222211121.221212222.2222.212211211122221211122212122
```

ACCEPTED by `vdw/verify_certificate.py`, which reports `>= 84`. Found by search
in 6469.7 s, cube 52 of 80. (`vdw/probe_A217236_a4_n83.json`)

**Upper bound.** `n = 84, j = 4` is unsatisfiable -- 7965.0 s, all 80 cubes
reporting an explicit verdict. (`vdw/probe_A217236_a4_n84.json`)

Together, `a(4) = 84`.

### 11.1 The witness is search, not the inherited construction

Section 4.3's construction applied to `a(3) = 79` gives `a(4) >= 80` for
nothing, four below the truth. That is the whole of what came free: the
colouring above was found by search at `n = 83`, so it is an independent object
rather than the previous term's certificate with a wildcard appended -- the
lower-bound qualification section 9.3 had to make for A217007 does not apply
here. Witnesses at `n = 80` (647.0 s), `n = 81` (1920.7 s) and `n = 82` were
found in an earlier pass over the family and are accepted by the standalone
verifier too; the `n = 82` colouring is the `n = 81` one with a single further
element, whereas the `n = 83` colouring above extends none of them -- it already
differs from all three at the second position.

### 11.2 Bracketing

Section 4.3's free bound put the floor at 80. A ceiling probe at `n = 87`,
placed on a predicted step of 8, refuted in 6688.4 s and bracketed the value in
`[80, 87]`. Bisection closed the interval: `n = 83` SAT (6469.7 s) raised the
floor to 84, `n = 85` UNSAT (9061.5 s) dropped the ceiling to 85, and `n = 84`
UNSAT (7965.0 s) fixed the term. Four probes settled it; the earlier climb of
section 11.1 had by then reached only `n = 82`. Monotonicity
(section 4.2) is what licenses this -- any UNSAT caps the answer and any SAT
raises the floor -- and it is the same argument as section 10.2, applied to a
bracket rather than to two ends approached in parallel.

The observed step is `a(4) - a(3) = 5`, against published differences

```
16, 4, 4
```

so an extrapolation from the last two steps would have said 83, which the
witness at `n = 83` refutes outright.

`[4,5]` at `k = 4` yields **80** cubes, against 76 for `[3,5]`, 75 for `[3,4]`,
40 for `[4,4]` and 36 for `[3,3]`.

### 11.3 The family gate

The gate was run before the extension was attempted, and passed: published
`a(3) = 79` was reproduced exactly -- SAT at `n = 78` with a verified witness
using all 3 wildcards (404.9 s) and UNSAT at `n = 79` (377.7 s), both at
`j = 3`.

### 11.4 The refutation, three ways

`n = 84, j = 4` was refuted in three symmetry configurations. As in section
5.4, these differ only in which symmetry-breaking constraints are active; they
share the encoding and the solver, so they do not check those.

| encoding | symmetry | solver | cubes | verdict | time |
|---|---|---|---|---|---|
| vdw4 | reversal ON | CaDiCaL 1.9.5 | k=4 | UNSAT | 7965.0 s |
| **vdw2** | **none at all** | CaDiCaL 1.9.5 | k=4 | **UNSAT** | 10959.3 s |
| vdw4 | reversal OFF | CaDiCaL 1.9.5 | k=4 | **UNSAT** | 16975.3 s |

The second row imposes no lex-leader constraint of any kind on this family and
so searches the full unreduced space; it cannot inherit an error from the
reversal-symmetry constraint. The third isolates that constraint inside the
otherwise identical encoding: with it switched off the same refutation took 2.1
times as long. `vdw2` also re-ran the satisfiable side at `n = 83` from scratch
and returned a verified witness of its own in 9892.7 s; it arrived at the same
colouring as above.
(`vdw/crosscheck_a4.json`, `AGREES: true`)

### 11.5 Honest qualification

The targets `4` and `5` are distinct, so as in A217058 the colour-swap breaker
emits no clauses and reversal symmetry is the only breaking in force -- which is
precisely the constraint the second and third rows above were run to isolate.

When this term was written up, the exhaustive encoding audit of section 5.1 did
**not** cover `[4,5]`: it covered `[3,4]`, `[3,3]`, `[3,5]`, `[3,3,3]` and
`[4,4]`, so both target values appearing here had been enumerated against the
definition, but never this pair together. The argument available at the time was
that the clause generator is generic in the targets and branches on no pair --
an argument, not the exhaustion the other four families enjoyed.

Rather than leave it at that, the audit was extended: `(10, 0, [4,5])` and
`(11, 1, [4,5])` were added to its case list on 2026-07-31 and both pass. The
CNF accepts exactly the colourings the definition accepts -- 538 and 7631
respectively, equal in both directions -- and symmetry breaking loses no orbit.
This family now rests on the same exhaustive check as the others, alongside the
family gate at the adjacent index, the crash-honest rule that every cube must
report explicitly (all 80 did at `n = 84`), and the three-way agreement of
section 11.4.

## References

- T. Ahmed, *Some new van der Waerden numbers and some van der Waerden-type
  numbers*, Integers **9** (2009), A06, 65–76.
  <http://www.integers-ejcnt.org/j6/j6.Abstract.html>
- T. Ahmed, *Some more van der Waerden numbers*, Journal of Integer Sequences
  **16** (2013), Article 13.4.4.
  <https://cs.uwaterloo.ca/journals/JIS/VOL16/Ahmed/ahmed2.html>
- T. Ahmed, *On computation of exact van der Waerden numbers*, Integers.

These are cited rather than redistributed. Copies were consulted locally during
this work and are deliberately **not** committed: they are third-party
publications, and bundling them into a repository that may later be made public
would be redistribution regardless of the journals being open access. The
published values they supply are recorded in `make_submission.py` and
`verify_all.py`, so every claim here remains checkable against the live OEIS API
without them.
- OEIS Foundation Inc., [A217058](https://oeis.org/A217058), The On-Line
  Encyclopedia of Integer Sequences.
- M. Heule, O. Kullmann et al., cube-and-conquer for hard combinatorial
  instances.
