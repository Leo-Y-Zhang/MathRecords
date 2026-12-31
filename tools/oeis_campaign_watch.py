"""Watch every OEIS submission in the campaign, not just the first. Read-only.

    python tools/oeis_campaign_watch.py [--interval 86400] [--max-hours 720]
                                        [--staging DIR]

What it does each cycle, for every target marked "live":

  * reads the entry from the OEIS's own export, github.com/oeis/oeisdata, which
    is renewed about once a day. oeis.org itself is not asked: its robots.txt
    keeps scripts out of /search, /draft and /history. So this sees what is
    published, not what an editor says about a draft;
  * a term a(idx) = val in it means that the submission was approved;
  * a higher revision number than last time means that the entry was changed;
  * on approval writes a loud "<seq> APPROVED - READ ME.txt" in the home
    directory naming what to submit next, then KEEPS RUNNING for the rest.

It makes no edits, submits nothing, sends nothing and holds no credential.
Approval and submission are the operator's acts alone.

Targets live in watch_targets.json in the staging folder:

    [{"seq": "A217058", "idx": 12, "val": 57, "live": true, "approved": false}]

Set "live": true the moment a draft is actually proposed; queued entries are
not polled, so a sequence nobody has submitted yet costs nothing.

The file is re-read every cycle, so withdrawing a target takes effect on the
next poll. It used to be read once at startup, which meant a withdrawal made
while the watcher ran was invisible to it: A217059 was pulled from the file on
2026-08-01 and the running process kept it, so the approval announcement would
have named a sequence the submission pack refuses -- at the exact moment the
operator is most likely to act on it. `verify_all.py` now also fails if this
file offers a term SUBMIT.md does not.
"""
from __future__ import annotations

import argparse
import json
import re
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_STAGING = Path.home() / "OEIS-upload"
UA = {"User-Agent": "MathRecords-oeis-watch/1.0"}
EXPORT = "https://raw.githubusercontent.com/oeis/oeisdata/main/seq/{}/{}.seq"
LOG: list[str] = []


def stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def get(url: str, timeout: int = 45) -> str | None:
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA),
                                    timeout=timeout) as resp:
            return resp.read().decode("utf-8", "replace")
    except Exception as exc:  # noqa: BLE001 - a failed poll must never kill the watcher
        LOG.append(f"    fetch failed {url.rsplit('/', 1)[-1]}: {exc}")
        return None


def read_entry(seq: str, text: str) -> tuple[int, str, dict[int, int]]:
    """(revision, its date, the terms by index) of an entry in the export's
    format: %I number and revision, %S %T %U the data, %O the first index."""
    line = {tag: rest.strip() for tag, name, rest in
            re.findall(r"^%(\w) (A\d{6})(.*)$", text, re.M) if name == seq}
    revision = re.match(r"#(\d+) (.+)", line.get("I", ""))
    offset = re.match(r"-?\d+", line.get("O", ""))
    data = [int(x) for tag in "STU" for x in line.get(tag, "").split(",") if x.strip()]
    if not (revision and offset and data):
        raise ValueError(f"not the entry of {seq}")
    return int(revision[1]), revision[2], dict(enumerate(data, int(offset[0])))


def read_targets(targets_file: Path, previous: list[dict] | None) -> list[dict]:
    """Re-read the target list. A bad read keeps the previous list, never kills
    the watcher -- same discipline as a failed fetch. Returning [] here would
    silently stop watching and the status file would look serene."""
    try:
        loaded = json.loads(targets_file.read_text(encoding="utf-8"))
        if not isinstance(loaded, list) or not all(isinstance(t, dict) for t in loaded):
            raise ValueError("expected a list of objects")
        return loaded
    except Exception as exc:  # noqa: BLE001
        if previous is None:
            raise
        LOG.append(f"[{stamp()}] could not re-read {targets_file.name}: {exc}"
                   f" -- keeping the list from the previous cycle")
        return previous


def load_versions(path: Path) -> dict[str, tuple]:
    """Revisions seen in an earlier run. Without this a restart re-baselines
    every entry, so a change made across the gap is never reported."""
    try:
        return {k: tuple(v) for k, v in
                json.loads(path.read_text(encoding="utf-8")).items()}
    except Exception:  # noqa: BLE001 - absent or unreadable is simply no baseline
        return {}


def write_status(targets: list[dict], status_file: Path) -> None:
    live = [t for t in targets if t.get("live") and not t.get("approved")]
    done = [t for t in targets if t.get("approved")]
    queued = [t for t in targets if not t.get("live") and not t.get("approved")]
    watching = ", ".join("{} (a({})={})".format(t["seq"], t["idx"], t["val"])
                         for t in live) or "(none)"
    head = [
        "OEIS campaign approval watch",
        f"Last update: {stamp()}",
        "",
        f"WATCHING : {watching}",
        f"APPROVED : {', '.join(t['seq'] for t in done) or '(none yet)'}",
        f"QUEUED   : {', '.join(t['seq'] for t in queued) or '(none)'}",
        "",
    ]
    status_file.write_text("\n".join(head) + "\n".join(LOG[-400:]) + "\n",
                           encoding="utf-8")


def announce(t: dict, targets: list[dict], staging: Path) -> None:
    queued = [q for q in targets if not q.get("approved") and q["seq"] != t["seq"]]
    nxt = "\n".join(f"  {q['seq']}  a({q['idx']}) = {q['val']}"
                    f"{'   <- already submitted, under review' if q.get('live') else ''}"
                    for q in queued) or "  (nothing left - the campaign is complete)"
    (Path.home() / f"{t['seq']} APPROVED - READ ME.txt").write_text(
        f"{t['seq']} a({t['idx']}) = {t['val']} HAS BEEN APPROVED AND PUBLISHED.\n\n"
        f"Detected {stamp()} by oeis_campaign_watch.py from the OEIS's daily export.\n\n"
        "STILL TO GO:\n" + nxt + "\n\n"
        "Before pasting anything, from the MathRecords checkout:\n"
        "  1. python verify_all.py                  (must exit 0)\n"
        "  2. python tools/sync_from_submit.py      (staged files match SUBMIT.md)\n"
        "  3. paste DATA, then the COMMENT with the wrapper dated TODAY, then the\n"
        "     new EXTENSIONS line BELOW the existing ones - never alter those.\n"
        "  4. Save changes, add the discussion note, then press\n"
        "     'These changes are ready for review by an OEIS Editor.'\n\n"
        "Text to paste: SUBMIT.md in the MathRecords checkout - the one source of\n"
        f"truth. Staged copies: {staging}\n"
        "No b-file upload is needed - none of these entries has one, so the OEIS\n"
        "regenerates it from DATA.\n",
        encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--interval", type=int, default=86400, help="seconds between polls")
    ap.add_argument("--max-hours", type=float, default=720.0, help="stop after this long")
    ap.add_argument("--staging", type=Path, default=DEFAULT_STAGING)
    args = ap.parse_args()

    targets_file = args.staging / "watch_targets.json"
    status_file = args.staging / "APPROVAL_STATUS.txt"
    versions_file = args.staging / "watch_versions.json"
    targets = read_targets(targets_file, None)
    deadline = time.time() + args.max_hours * 3600.0
    versions = load_versions(versions_file)
    LOG.append(f"[{stamp()}] campaign watch started, every {args.interval}s for "
               f"{args.max_hours:.0f}h. Read-only; submits nothing.")
    if versions:
        LOG.append(f"[{stamp()}] resuming from revisions seen by an earlier run: "
                   + ", ".join(f"{s} #{v[0]}" for s, v in sorted(versions.items()))
                   + " -- a change across a restart is still reported")
    write_status(targets, status_file)

    while time.time() < deadline:
        # Re-read every cycle: a target withdrawn while this runs must stop being
        # watched and must not appear in the approval announcement.
        targets = read_targets(targets_file, targets)
        for t in targets:
            if not t.get("live") or t.get("approved"):
                continue
            seq = t["seq"]
            body = get(EXPORT.format(seq[:4], seq))
            if not body:
                continue
            try:
                revision, day, terms = read_entry(seq, body)
            except ValueError as exc:
                LOG.append(f"[{stamp()}] {exc}")
                continue
            LOG.append(f"[{stamp()}] {seq} revision #{revision}, "
                       f"a({t['idx']}) = {terms.get(t['idx'], 'not published')}")
            seen = versions.get(seq)
            if seen is not None and revision > int(seen[0]):
                LOG.append(f"[{stamp()}] {seq} ENTRY CHANGED: revision #{revision} "
                           f"of {day} -- read https://oeis.org/{seq}")
            versions[seq] = (revision, day)
            if terms.get(t["idx"]) == t["val"]:
                LOG.append(f"[{stamp()}] *** {seq} APPROVED: "
                           f"a({t['idx']}) = {t['val']} ***")
                t["approved"] = True
                announce(t, targets, args.staging)
                targets_file.write_text(json.dumps(targets, indent=1), encoding="utf-8")

        versions_file.write_text(
            json.dumps({s: list(v) for s, v in versions.items()}, indent=1),
            encoding="utf-8")
        write_status(targets, status_file)
        # `all()` is True on an empty list, so an emptied or truncated target file
        # would otherwise be reported as a completed campaign.
        if targets and all(t.get("approved") for t in targets):
            LOG.append(f"[{stamp()}] every target approved - campaign complete")
            write_status(targets, status_file)
            return 0
        time.sleep(args.interval)

    LOG.append(f"[{stamp()}] watch window elapsed; restart if wanted")
    write_status(targets, status_file)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
