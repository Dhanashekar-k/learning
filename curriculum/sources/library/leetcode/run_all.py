"""
Progress dashboard.  Run:  python3 run_all.py

Runs every checker and shows what is left. No arguments.
"""
import subprocess, sys, os, re

FILES = [
    ("block0.py",    6,  "warm-ups — the frame, six times"),
    ("block1.py",    8,  "the frame + the three shapes   <- everything else is an instance"),
    ("block2.py",    4,  "iterative traversals"),
    ("block3.py",    6,  "BFS and levels"),
    ("block4.py",    7,  "BSTs"),
    ("block5.py",    4,  "construction + serialization"),
    ("block6.py",    7,  "the idioms"),
    ("block9.py",   10,  "the gaps  (* 1038 is the only algorithmic one)"),
    ("exit_test.py", 4,  "THE GATE — timed, no notes"),
    ("drill.py",     4,  "four UNSEEN mediums — tests transfer"),
]
HERE = os.path.dirname(os.path.abspath(__file__))


def run(fname):
    p = os.path.join(HERE, fname)
    if not os.path.exists(p):
        return None, [], "missing"
    try:
        out = subprocess.run([sys.executable, p], capture_output=True, text=True,
                             timeout=120, cwd=HERE).stdout
    except subprocess.TimeoutExpired:
        return None, [], "TIMEOUT (infinite loop?)"
    m = re.search(r"SCORE (\d+)/(\d+)", out) or re.search(r"\s(\d+)/(\d+) passed", out) \
        or re.search(r"^\s+(\d+)/(\d+)\s", out, re.M)
    got = int(m.group(1)) if m else 0
    todo = re.findall(r"\.\.\.\.\s+(\S+)", out)
    fails = re.findall(r"FAIL\s+(\S+)", out)
    return got, todo, fails


def main():
    print()
    print(f"  {'file':14}{'done':>7}  {'':2}  {'what it is':46}")
    print("  " + "-"*74)
    total_done = total_all = 0
    next_up = None
    for fname, n, desc in FILES:
        got, todo, fails = run(fname)
        if got is None:
            print(f"  {fname:14}{'?':>8}   {'':2} {fails}")
            continue
        total_done += got; total_all += n
        bar = "#" * got + "." * (n - got)
        mark = "OK" if got == n else "  "
        print(f"  {fname:14}{f'{got}/{n}':>7}  {mark:2}  {desc:46}[{bar}]")
        if fails:
            print(f"  {'':14}{'':7}      failing: {', '.join(sorted(set(fails)))}")
        if got < n and next_up is None:
            next_up = (fname, todo, fails)

    pct = 100 * total_done / total_all if total_all else 0
    print("  " + "-"*74)
    print(f"  {'TOTAL':14}{f'{total_done}/{total_all}':>7}      {pct:.0f}% of checks passing")

    if next_up:
        fname, todo, fails = next_up
        print(f"\n  next: {fname}")
        if todo:  print(f"        unwritten: {', '.join(todo)}")
        if fails: print(f"        failing:   {', '.join(sorted(set(fails)))}")
    else:
        print("\n  All clear. Run exit_test.py once more and note the elapsed time.")
    print("\n  If you run short on time, the three that matter are:")
    print("     block1.py  (the frame)   exit_test.py  (the gate)   drill.py  (transfer)\n")


if __name__ == "__main__":
    main()
