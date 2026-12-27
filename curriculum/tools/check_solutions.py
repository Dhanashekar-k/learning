#!/usr/bin/env python3
"""Run the DSA 50 solution checkers (curriculum/sources/dsa/solutions/<id>/check.py) on Python 3.14.

Each checker runs every approach in solutions.md against the brute force on 300+ random small inputs and
hand-picked edge cases, checks loop.md's adversarial tests, and times the optimised approaches at the maximum
constraint size (see solutions/harness.py).

Blocks follow the 7 + 1 cycle (gen_cycle.py BLOCKS): block k is the learning days before Test k plus Test k
itself, read from the built pack (curriculum/dist/pack-index.json, rebuilt if missing).

  python3 curriculum/tools/check_solutions.py --block 1            required problems of block 1
  python3 curriculum/tools/check_solutions.py --block 1 --require  ... and fail if any has no checker
  python3 curriculum/tools/check_solutions.py --all                every problem that has a checker
  python3 curriculum/tools/check_solutions.py --lc 1 49 76         just these
  options: --optional (optional problems of the block instead), --python PATH, -j N
"""
import argparse, json, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
CUR = os.path.dirname(HERE)
SOL = os.path.join(CUR, "sources", "dsa", "solutions")
INDEX = os.path.join(CUR, "dist", "pack-index.json")


def find_python(explicit):
    cands = [explicit] if explicit else []
    if os.environ.get("PY314"):
        cands.append(os.environ["PY314"])
    try:
        out = subprocess.run(["uv", "python", "find", "3.14"], capture_output=True, text=True, timeout=60)
        if out.returncode == 0 and out.stdout.strip():
            cands.append(out.stdout.strip().splitlines()[-1])
    except (OSError, subprocess.TimeoutExpired):
        pass
    cands.append("python3.14")
    for c in cands:
        try:
            v = subprocess.run([c, "-c", "import sys; print(sys.version_info[:2])"], capture_output=True, text=True, timeout=30)
        except OSError:
            continue
        if v.returncode == 0 and v.stdout.strip() == "(3, 14)":
            return c
    sys.exit("Python 3.14 not found (LeetCode's version). Install it with: uv python install 3.14")


def folder_id(t):
    m = t.get("meta") or {}
    if m.get("lc"):
        return str(m["lc"])
    if m.get("a2z"):
        return m["a2z"]
    return None


def blocks():
    """[[problem task, ...] for each block], in day order, from the built pack."""
    if not os.path.exists(INDEX):
        subprocess.run([sys.executable, os.path.join(CUR, "build_pack.py")], check=True, cwd=CUR)
    pack = json.load(open(INDEX, encoding="utf-8"))
    units = [u for u in pack["units"] if u["trackId"] == "dsa"]
    by_unit = {}
    for t in pack["tasks"]:
        if t["trackId"] == "dsa" and t["type"] == "problem":
            by_unit.setdefault(t["unitId"], []).append(t)
    rank = {}
    for tp in pack["topics"]:
        for i, tid in enumerate(tp["taskIds"]):
            rank[tid] = i
    out, cur = [], []
    for u in units:
        cur += sorted(by_unit.get(u["id"], []), key=lambda t: rank.get(t["id"], 0))
        if u.get("kind") in ("test", "final"):
            out.append(cur)
            cur = []
    if cur:
        out[-1] += cur
    return out


def run_one(py, pid):
    path = os.path.join(SOL, pid, "check.py")
    t0 = time.perf_counter()
    try:
        r = subprocess.run([py, path], capture_output=True, text=True, timeout=600, cwd=os.path.join(SOL, pid))
        out = (r.stdout + r.stderr).strip()
        ok = r.returncode == 0
    except subprocess.TimeoutExpired:
        out, ok = f"TIMEOUT {pid} (600 s)", False
    return pid, ok, out, time.perf_counter() - t0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--block", type=int, action="append", help="block number 1-7 (repeatable)")
    ap.add_argument("--all", action="store_true", help="every problem that has a checker")
    ap.add_argument("--lc", nargs="+", help="problem folder ids (LeetCode numbers or a2z-<n>)")
    ap.add_argument("--optional", action="store_true", help="with --block: the optional problems instead")
    ap.add_argument("--require", action="store_true", help="fail when a selected problem has no checker")
    ap.add_argument("--python", help="path to a Python 3.14 interpreter")
    ap.add_argument("-j", type=int, default=os.cpu_count() or 2)
    a = ap.parse_args()
    py = find_python(a.python)
    missing, ids = [], []
    if a.lc:
        ids = list(a.lc)
    elif a.block:
        bl = blocks()
        for k in a.block:
            for t in bl[k - 1]:
                if t["required"] == (not a.optional):
                    pid = folder_id(t)
                    if pid and os.path.exists(os.path.join(SOL, pid, "check.py")):
                        ids.append(pid)
                    else:
                        missing.append(f"{t['title']} ({t['id']})")
    elif a.all:
        ids = sorted((d for d in os.listdir(SOL) if os.path.exists(os.path.join(SOL, d, "check.py"))),
                     key=lambda d: (not d.isdigit(), int(d) if d.isdigit() else 0, d))
    else:
        ap.error("give --block, --all or --lc")
    print(f"Python {py}; {len(ids)} checkers" + (f"; {len(missing)} selected problems have none" if missing else ""))
    results = []
    with ThreadPoolExecutor(max_workers=max(1, a.j)) as ex:
        for pid, ok, out, dt in ex.map(lambda p: run_one(py, p), ids):
            results.append((pid, ok))
            print(out if out else f"{'OK' if ok else 'FAIL'} {pid}")
    bad = [p for p, ok in results if not ok]
    for m in missing:
        print("MISSING", m)
    print(f"\n{len(results) - len(bad)} passed, {len(bad)} failed" + (f", {len(missing)} missing" if missing else ""))
    sys.exit(1 if bad or (a.require and missing) else 0)


if __name__ == "__main__":
    main()
