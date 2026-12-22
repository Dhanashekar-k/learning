"""
BLOCK 9 — the gaps.  Run:  python3 block9.py

An audit of what the other eight files exercise found ONE algorithmic hole and a
set of problem-coverage holes. This closes both.

  REQUIRED — a shape nothing else exercises:
    greater_sum_tree  LC 1038  reverse in-order (right, node, left) = DESCENDING

  OPTIONAL — variations of idioms you already practise elsewhere, ordered by value:
    longest_univalue  LC 687   543's third sibling; accumulator with a guard
    path_sum_ii       LC 113   backtracking that returns LISTS -> the aliasing bug
    flatten           LC 114   preorder rewiring, O(1) space
    duplicate_subtrees LC 652  serialize-as-key, counting variant
    is_cousins        LC 993   (node, parent, depth) in the queue
    find_leaves       LC 366   a node's output index IS its height
    count_complete    LC 222   O(log^2 n); the constraint is the problem
    is_complete       LC 958   the one place you DO push None into the queue
    range_sum_bst     LC 938   prune with the ordering
"""
from collections import deque, defaultdict
from tree import TreeNode, build, dump

TODO = object()


# ============ REQUIRED ==================================================
def greater_sum_tree(root):
    """LC 1038 / 538. Replace each node's value with the sum of all keys >= it.
    Return the root. (Reverse in-order + a running total.)"""
    return TODO


# ============ OPTIONAL ==================================================
def longest_univalue(root):
    """LC 687. Longest path where every node has the same value, in EDGES."""
    return TODO


def path_sum_ii(root, target):
    """LC 113. ALL root-to-leaf paths summing to target, as lists of values."""
    return TODO


def flatten(root):
    """LC 114. Rewire into a right-only chain in preorder. Return the root."""
    return TODO


def duplicate_subtrees(root):
    """LC 652. Values of the roots of all duplicated subtrees, sorted ascending."""
    return TODO


def is_cousins(root, x, y):
    """LC 993. Same depth, different parents."""
    return TODO


def find_leaves(root):
    """LC 366. Collect leaves, strip, repeat -- but do it in ONE pass."""
    return TODO


def count_complete(root):
    """LC 222. Count nodes of a COMPLETE tree in better than O(n)."""
    return TODO


def is_complete(root):
    """LC 958. Every level full except the last, which fills left to right."""
    return TODO


def range_sum_bst(root, lo, hi):
    """LC 938. Sum of values in [lo, hi]. Prune with the ordering."""
    return TODO


# ------------------------------------------------------------ checker
CASES = {
    "greater_sum_tree": ("t-out", [
        ([4,1,6,0,2,5,7,None,None,None,3,None,None,None,8],
         [30,36,21,36,35,26,15,None,None,None,33,None,None,None,8]),
        ([0,None,1], [1,None,1]), ([1,0,2], [3,3,2]), ([3,1,5], [8,9,5]), ([1], [1]),
    ]),
    "longest_univalue": ("t", [
        ([5,4,5,1,1,None,5], 2), ([1,4,5,4,4,None,5], 2), ([1], 0), ([], 0),
        ([1,1,1,1,1,1,1], 4),
    ]),
    "path_sum_ii": ("t+int", [
        (([5,4,8,11,None,13,4,7,2,None,None,5,1], 22), [[5,4,11,2],[5,8,4,5]]),
        (([1,2,3], 5), []), (([1,2], 3), [[1,2]]), (([], 0), []),
    ]),
    "flatten": ("t-out", [
        ([1,2,5,3,4,None,6], [1,None,2,None,3,None,4,None,5,None,6]),
        ([], []), ([0], [0]), ([1,2], [1,None,2]), ([1,None,2], [1,None,2]),
    ]),
    "duplicate_subtrees": ("t", [
        ([1,2,3,4,None,2,4,None,None,4], [2,4]), ([2,1,1], [1]),
        ([2,2,2,3,None,3,None], [2,3]), ([1,2,3], []),
    ]),
    "is_cousins": ("t+pq", [
        (([1,2,3,4], 4, 3), False), (([1,2,3,None,4,None,5], 5, 4), True),
        (([1,2,3,None,4], 2, 3), False),
        (([1,2,2,3,None,None,4], 3, 4), True),     # parents have the SAME value
    ]),
    "find_leaves": ("t", [
        ([1,2,3,4,5], [[4,5,3],[2],[1]]), ([1], [[1]]), ([], []), ([1,2], [[2],[1]]),
    ]),
    "count_complete": ("t", [
        (list(range(1,7)), 6), ([], 0), ([1], 1), (list(range(1,16)), 15),
        (list(range(1,9)), 8), (list(range(1,13)), 12),
    ]),
    "is_complete": ("t", [
        ([1,2,3,4,5,6], True), ([1,2,3,4,5,None,7], False), ([1], True), ([], True),
        ([1,2,3,4,None,6], False),
    ]),
    "range_sum_bst": ("t+2int", [
        (([10,5,15,3,7,None,18], 7, 15), 32),
        (([10,5,15,3,7,13,18,1,None,6], 6, 10), 23),
        (([1], 1, 1), 1), (([2,1,3], 5, 9), 0),
    ]),
}
REQUIRED = {"greater_sum_tree"}


def main():
    passed = req_ok = 0
    for name, (kind, cases) in CASES.items():
        fn = globals()[name]
        try:
            probe = (fn(build([2,1,3]), 1) if kind == "t+int" else
                     fn(build([2,1,3]), 1, 3) if kind in ("t+pq", "t+2int") else
                     fn(build([2,1,3])))
        except Exception:
            probe = None
        tag = "*" if name in REQUIRED else " "
        if probe is TODO:
            print(f"  ....{tag} {name:20} not written yet"); continue
        bad = None
        for case in cases:
            if kind in ("t", "t-out"):
                arr, want = case; args = (build(arr),)
            elif kind == "t+int":
                (arr, k), want = case; args = (build(arr), k)
            else:
                (arr, a, b), want = case; args = (build(arr), a, b)
            try:
                got = fn(*args)
                if kind == "t-out": got = dump(got)
            except Exception as e:
                bad = (case[0], f"{type(e).__name__}: {e}", want); break
            if got != want:
                bad = (case[0], got, want); break
        if bad is None:
            passed += 1; req_ok += (name in REQUIRED)
            print(f"  PASS{tag} {name:20} all {len(cases)} cases")
        else:
            arg, got, want = bad
            print(f"  FAIL{tag} {name:20} {str(arg)[:30]:32} got {got}   want {want}")
    print(f"\n  {passed}/10 passed   (* = required: {req_ok}/1)")
    print("  Only the starred one closes an algorithmic gap. The rest are problem coverage.\n")


if __name__ == "__main__":
    main()
