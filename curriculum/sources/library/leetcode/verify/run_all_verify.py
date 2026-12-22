"""Re-run every verification script. Each one is the executable proof behind one .md file.

    python3 run_all_verify.py

Every solution in the nine *-complete.md reference files lives here too, checked against
LeetCode's own examples plus randomized differential testing against brute-force references.
If you change a solution in the notes, change it here and re-run.
"""
import subprocess, sys, time
FILES = [("v_tp.py",   "03-two-pointers-complete.md"),
         ("v_hash.py", "04-hashing-complete.md"),
         ("v_win.py",  "07-sliding-window-complete.md"),
         ("v_bs.py",   "08-binary-search-complete.md"),
         ("v_stk.py",  "09-stacks-monotonic-complete.md"),
         ("v_heap.py", "11-heaps-intervals-complete.md"),
         ("v_ll.py",   "12-linked-lists-design-complete.md"),
         ("v_bt.py",   "13-backtracking-complete.md"),
         ("v_dp.py",   "14-greedy-dp-complete.md")]
total = 0; failed = []
for script, doc in FILES:
    t = time.perf_counter()
    r = subprocess.run([sys.executable, script], capture_output=True, text=True)
    last = [l for l in r.stdout.strip().split("\n") if "checks pass" in l]
    line = last[-1].strip() if last else "NO SUMMARY LINE"
    if r.returncode: failed.append(script)
    n = int(line.split(":")[1].split("/")[0]) if last else 0
    total += n
    print(f"  {'ok ' if not r.returncode else 'FAIL'}  {script:10} {line:38} {time.perf_counter()-t:5.1f}s  -> {doc}")
print(f"\n  {total} checks total, {len(failed)} script(s) failed" + (f": {failed}" if failed else ""))
