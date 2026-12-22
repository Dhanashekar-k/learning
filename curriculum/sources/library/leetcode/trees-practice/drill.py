"""
TREES — COLD DRILL.  Run:  python3 drill.py

Four unseen mediums. None appears anywhere in blocks 0-7.
10 minutes each, narrated out loud as if someone is watching you type.

BEFORE writing a line of any of them, say the four things:
    1. expected complexity (from the constraints)
    2. the brute force
    3. the likely bottleneck
    4. the most dangerous edge case

Then name the SHAPE from block 1 before you name the code.

  good_nodes        LC 1448   Count Good Nodes
  max_ancestor_diff LC 1026   Maximum Difference Between Node and Ancestor
  longest_zigzag    LC 1372   Longest ZigZag Path
  average_subtree   LC 2265   Count Nodes Equal to Average of Subtree
"""
import time
from tree import TreeNode, build

START = time.time()
TODO = object()


def good_nodes(root):
    """LC 1448. A node X is GOOD if no node on the path from root to X has a
    value greater than X. Count the good nodes. (The root is always good.)"""
    return TODO


def max_ancestor_diff(root):
    """LC 1026. Max |a.val - b.val| over all pairs where a is an ancestor of b."""
    return TODO


def longest_zigzag(root):
    """LC 1372. A zigzag path alternates left/right at every step. Return its
    LENGTH IN MOVES (a single node is 0)."""
    return TODO


def average_subtree(root):
    """LC 2265. Count nodes whose value equals the average of its own subtree,
    using INTEGER division (floor). A leaf always counts."""
    return TODO


# ========================================================================
CASES = {
    "good_nodes": (good_nodes, [
        ([3,1,4,3,None,1,5], 4), ([3,3,None,4,2], 3), ([1], 1),
        ([2,None,4,10,8,None,None,4], 4), ([9,None,3,6], 1), ([-1,-2,-3], 1),
    ]),
    "max_ancestor_diff": (max_ancestor_diff, [
        ([8,3,10,1,6,None,14,None,None,4,7,13], 7), ([1,None,2,None,0,3], 3),
        ([2,None,0,1], 2), ([1,None,2], 1), ([5], 0),
    ]),
    "longest_zigzag": (longest_zigzag, [
        ([1,None,1,1,1,None,None,1,1,None,1,None,None,None,1], 3),
        ([1,1,1,None,1,None,None,1,1,None,1], 4),
        ([1], 0), ([1,2], 1), ([1,None,2], 1),
    ]),
    "average_subtree": (average_subtree, [
        ([4,8,5,0,1,None,6], 5), ([1], 1), ([0,None,0], 2),
        ([5,2,8,1,3], 4), ([1,2,3,4,5,6,7], 4),
    ]),
}
HINTS = {
    "good_nodes":        "shape 2 (top-down): carry the running max down the path",
    "max_ancestor_diff": "shape 2: carry the running MIN and MAX; answer at the leaves",
    "longest_zigzag":    "shape 3 (accumulator) + tuple: return (len if I go left, len if I go right)",
    "average_subtree":   "widened return: (sum, count) -- you cannot get an average from an average",
}


def main():
    mins = (time.time() - START) / 60
    score = 0
    for name, (fn, cases) in CASES.items():
        if fn(build([1, 2, 3])) is TODO:
            print(f"  ....  {name:20} not written        [{HINTS[name]}]"); continue
        bad = None
        for arr, want in cases:
            try:
                got = fn(build(arr))
            except Exception as e:
                bad = (arr, f"{type(e).__name__}: {e}", want); break
            if got != want:
                bad = (arr, got, want); break
        if bad is None:
            score += 1; print(f"  PASS  {name:20} all {len(cases)} cases")
        else:
            arr, got, want = bad
            print(f"  FAIL  {name:20} {str(arr)[:34]:36} got {got}  want {want}")
            print(f"        hint: {HINTS[name]}")
    print(f"\n  {score}/4      elapsed: {mins:.1f} min   (target 40)")
    print("  3 of 4 with clean narration is a pass.\n")


if __name__ == "__main__":
    main()
