"""Confirm the answer a second time through a separate script.

The upper bound is the fragile half, so it is re-established without the part of
vdw4 most likely to be wrong, its reversal symmetry constraint:

  vdw2.py    the earlier implementation, which has no such constraint at all --
             so if that constraint were subtly wrong, this run would disagree
  vdw4.py    again, with the constraint switched off

What this does not vary: vdw2 always solves with the same CaDiCaL as vdw4, its
encoding is a duplicate of vdw4's rather than a second derivation, and the five
committed verdicts were all run at vdw4's cube depth, k=4.  --engine reaches the
vdw4 half only.  An error in the shared encoding is for encoding_audit.py to
catch, and one in the solver for cube_certify.py, whose proofs drat-trim checks.

Agreement is not proof.  Disagreement is decisive: it means stop and do not
publish.

The lower bound needs none of this -- it is checked by verify_certificate.py,
which shares no code with any solver.

Usage:  python cross_check.py <n_unsat> <n_witness> <j> <t1> <t2> [--engine X]
"""
import argparse
import json
import os
import time

import vdw2
import vdw4

HERE = os.path.dirname(os.path.abspath(__file__))


def log(m):
    print(f'[{time.strftime("%H:%M:%S")}] {m}', flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('n_unsat', type=int, help='the claimed value a(j)')
    ap.add_argument('n_witness', type=int, help='a(j)-1, where a witness exists')
    ap.add_argument('j', type=int)
    ap.add_argument('targets', type=int, nargs='+')
    # Cadical195 + k=4, NOT Cadical300 + k=5. PAPER.md section 5.4 records that the
    # Cadical300/k=5 combination was started and stopped after 7.4 HOURS without
    # finishing, with twice the workers, and calls it "poorly matched". Those were
    # the old defaults here, which is a trap: the disjointness that carries the
    # scientific weight is vdw2 having NO lex-leader constraint at all, not the
    # solver version or the cube depth. Keep the part that matters and use the
    # settings that actually terminate.
    ap.add_argument('--engine', default='Cadical195',
                    help='solver for the vdw4 half; vdw2 always uses Cadical195')
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--k', type=int, default=4)
    a = ap.parse_args()

    out = {'claim': a.n_unsat, 'j': a.j, 'targets': a.targets,
           'engine': a.engine, 'k': a.k}
    log(f'cross-checking a({a.j}) = {a.n_unsat} for targets {a.targets}')

    # 1. the old engine, no reversal symmetry
    log(f'[1/3] vdw2 (no reversal symmetry) + Cadical195, k={a.k}: '
        f'UNSAT at n={a.n_unsat}?')
    t0 = time.time()
    sat_hi, _ = vdw2.solve_par(a.n_unsat, a.j, a.targets, k=a.k,
                               workers=a.workers)
    out['vdw2_unsat_confirmed'] = not sat_hi
    out['vdw2_sec'] = time.time() - t0
    log(f'      {"UNSAT confirmed" if not sat_hi else "*** SAT -- CLAIM IS WRONG ***"}'
        f'  {out["vdw2_sec"]:.1f}s')

    # 2. same question through the new engine with the constraint switched off
    log(f'[2/3] vdw4 with revsym disabled: UNSAT at n={a.n_unsat}?')
    t0 = time.time()
    sat_hi2, _ = vdw4.solve(a.n_unsat, a.j, a.targets, k=a.k,
                            workers=a.workers, revsym=False, engine=a.engine)
    out['vdw4_norevsym_unsat_confirmed'] = not sat_hi2
    out['vdw4_norevsym_sec'] = time.time() - t0
    log(f'      {"UNSAT confirmed" if not sat_hi2 else "*** SAT -- CLAIM IS WRONG ***"}'
        f'  {out["vdw4_norevsym_sec"]:.1f}s')

    # 3. the witness, re-found independently and re-verified
    log(f'[3/3] independent witness at n={a.n_witness}')
    t0 = time.time()
    sat_lo, col = vdw2.solve_par(a.n_witness, a.j, a.targets, k=a.k,
                                 workers=a.workers)
    good, wild, bad = vdw2.check(col, a.targets, a.j) if sat_lo else (False, None, 'no model')
    out['vdw2_witness_found'] = bool(sat_lo)
    out['vdw2_witness_verified'] = bool(good)
    out['vdw2_witness_wildcards'] = wild
    out['vdw2_sec_witness'] = time.time() - t0
    if sat_lo and good:
        cert = ''.join('.' if c == 0 else str(c) for c in col)
        out['vdw2_certificate'] = cert
        open(os.path.join(HERE, f'cert_crosscheck_n{a.n_witness}.txt'), 'w').write(cert)
        log(f'      witness found and verified ({wild}/{a.j} wildcards)')
        log(f'      {cert}')
    else:
        log(f'      *** no verified witness: {bad} ***')

    ok = (out['vdw2_unsat_confirmed'] and out['vdw4_norevsym_unsat_confirmed']
          and out['vdw2_witness_verified'])
    out['AGREES'] = bool(ok)
    # Verdict files used to be keyed by j alone, so two families sharing a term
    # index wrote to the same path: the second run destroyed the first family's
    # only verdict, and until then that verdict silently vouched for the wrong
    # claim. j=7 is shared by A217007, A217008 and A217060, and j=4 by A217236
    # and A217237, so this was a live collision waiting to happen. This script
    # is not told the sequence name, but (j, targets) identifies the family, so
    # a run whose targets differ from an existing verdict is written alongside
    # it rather than over it.
    path = os.path.join(HERE, f'crosscheck_a{a.j}.json')
    if os.path.exists(path):
        try:
            existing = json.load(open(path))
        except (ValueError, OSError):
            existing = None
        if isinstance(existing, dict) and list(existing.get('targets') or []) != list(a.targets):
            suffix = '-'.join(str(t) for t in a.targets)
            path = os.path.join(HERE, f'crosscheck_a{a.j}_t{suffix}.json')
            log(f'a verdict for a({a.j}) with different targets '
                f'{existing.get("targets")} already exists; writing {os.path.basename(path)} '
                f'rather than overwriting it')
    json.dump(out, open(path, 'w'), indent=1)
    log('')
    log('CROSS-CHECK AGREES' if ok else '*** CROSS-CHECK DISAGREES -- DO NOT PUBLISH ***')
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
