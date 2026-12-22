"""
BLOCK 4 — binary search trees.  Run:  python3 block4.py

Seven functions. Five of them are "walk in-order and do one thing"; two are the
O(h) descent. If you find yourself writing a general tree traversal for a BST
problem, stop -- you are throwing away the ordering.

  is_valid_bst    LC 98    write it BOTH ways; bounds first
  kth_smallest    LC 230   in-order + early exit -> O(h + k)
  search_bst      LC 700   the O(h) descent
  insert_into_bst LC 701   the `root.left = insert(root.left, v)` pattern
  lca_bst         LC 235   first node between p and q
  min_diff        LC 530   closest pair is ADJACENT in in-order
  find_mode       LC 501   run-counting; NOTE this BST allows duplicates
"""
from tree import TreeNode, build, dump, bst_from

TODO = object()


def is_valid_bst(root):
    """LC 98. Strict: duplicates are NOT allowed."""
    return TODO


def kth_smallest(root, k):
    """LC 230, 1-indexed. Should touch O(h + k) nodes, not all n."""
    return TODO


def search_bst(root, val):
    """LC 700. Return the SUBTREE rooted at val, or None."""
    return TODO


def insert_into_bst(root, val):
    """LC 701. Return the root. Insert at a leaf; the value is guaranteed absent."""
    return TODO


def lca_bst(root, p, q):
    """LC 235. p and q are values present in the tree. Return the NODE."""
    return TODO


def min_diff(root):
    """LC 530. Minimum absolute difference between any two nodes."""
    return TODO


def find_mode(root):
    """LC 501. All modes, ascending. This problem's BST uses <= and >=, so
    duplicates are legal. O(1) extra space beyond the output is the follow-up."""
    return TODO


# ------------------------------------------------------------ checker

CASES = {
    "is_valid_bst": ("t", [
        ([2,1,3],                      True),
        ([5,1,4,None,None,3,6],        False),
        ([5,4,6,None,None,3,7],        False),   # local check passes this
        ([3,None,4,2],                 False),   # minimal killer
        ([10,5,15,None,None,6,20],     False),
        ([],                           True),
        ([1,1],                        False),   # duplicates are invalid here
        ([-2147483648],                True),    # sentinel trap
        ([2147483647],                 True),
    ]),
    "kth_smallest": ("t+k", [
        (([3,1,4,None,2], 1),                  1),
        (([5,3,6,2,4,None,None,1], 3),         3),
        (([1], 1),                             1),
        (([2,1,3], 2),                         2),
        (([2,1,3], 3),                         3),
    ]),
    "search_bst": ("t+k", [
        (([4,2,7,1,3], 2),   [2,1,3]),
        (([4,2,7,1,3], 5),   []),
        (([4,2,7,1,3], 4),   [4,2,7,1,3]),
        (([1], 1),           [1]),
    ]),
    "insert_into_bst": ("t+k", [
        (([4,2,7,1,3], 5),   [4,2,7,1,3,5]),
        (([], 5),            [5]),
        (([1], 2),           [1,None,2]),
        (([40,20,60,10,30,50,70], 25), [40,20,60,10,30,50,70,None,None,25]),
    ]),
    "lca_bst": ("t+pq", [
        (([6,2,8,0,4,7,9,None,None,3,5], 2, 8), 6),
        (([6,2,8,0,4,7,9,None,None,3,5], 2, 4), 2),
        (([6,2,8,0,4,7,9,None,None,3,5], 3, 5), 4),
        (([2,1], 2, 1),                          2),
    ]),
    "min_diff": ("t", [
        ([4,2,6,1,3],              1),
        ([1,0,48,None,None,12,49], 1),
        ([10,5,15,None,9],         1),   # closest pair is NOT parent-child
        ([2,1,3],                  1),
        ([1,None,5,None,None,None,None], 4),
    ]),
    "find_mode": ("t", [
        ([1,None,2,2],   [2]),
        ([0],            [0]),
        ([1,None,2],     [1,2]),
        ([2,1,3],        [1,2,3]),
        ([1,None,2,2,None], [2]),
    ]),
}
RETURNS_TREE = {"search_bst", "insert_into_bst"}
RETURNS_NODE = {"lca_bst"}


def main():
    passed = 0
    for name, (kind, cases) in CASES.items():
        fn = globals()[name]
        probe = (fn(build([2,1,3]), 1) if kind == "t+k" else
                 fn(build([2,1,3]), 1, 3) if kind == "t+pq" else
                 fn(build([2,1,3])))
        if probe is TODO:
            print(f"  ....  {name:16} not written yet"); continue
        bad = None
        for case in cases:
            if kind == "t":
                arr, want = case; args = (build(arr),)
            elif kind == "t+k":
                (arr, k), want = case; args = (build(arr), k)
            else:
                (arr, p, q), want = case; args = (build(arr), p, q)
            try:
                got = fn(*args)
                if name in RETURNS_TREE: got = dump(got)
                if name in RETURNS_NODE: got = got.val if got is not None else None
            except Exception as e:
                bad = (case[0], f"{type(e).__name__}: {e}", want); break
            if got != want:
                bad = (case[0], got, want); break
        if bad is None:
            passed += 1; print(f"  PASS  {name:16} all {len(cases)} cases")
        else:
            arg, got, want = bad
            print(f"  FAIL  {name:16} {str(arg)[:34]:36} got {got}   want {want}")
    print(f"\n  {passed}/7 passed", "— Block 4 clear." if passed == 7 else "— keep going.")


if __name__ == "__main__":
    main()
