"""
BLOCK 6 — tricks and patterns.  Run:  python3 block6.py

Seven problems, seven reusable idioms. These are the ones that turn an unseen
tree problem into one you have already solved.

  rob             LC 337   tuple contract: return a PAIR of states
  width           LC 662   (node, index) in the queue; index encoding
  path_sum_iii    LC 437   prefix sums along a path + UNDO on the way back up
  distance_k      LC 863   parent map: turn the tree into a graph on purpose
  lca             LC 236   return the NODE, not a bool
  all_paths       LC 257   backtracking: choose / recurse / un-choose
  is_subtree      LC 572   serialize a subtree and use the string as a key
"""
from collections import deque, defaultdict
from tree import TreeNode, build, perfect, chain

TODO = object()


def rob(root):
    """LC 337. Cannot rob two directly-linked houses. Return the max total."""
    def dfs(node):
        if not node:
            return (0,0)

        left_rob, left_skip=dfs(node.left)
        right_rob, right_skip = dfs(node.right)

        rob_current = node.val+left_skip+right_skip
        skip_current = right_rob+left_rob

        return(rob_current,skip_current)

        robbed, skipped = dfs(node)
        return max(robbed,skipped)


def width(root):
    """LC 662. Max width of any level, counting null gaps BETWEEN the end nodes."""
    return TODO


def path_sum_iii(root, target):
    """LC 437. Number of DOWNWARD paths summing to target. Any start, any end."""
    return TODO


def distance_k(root, target_val, k):
    """LC 863. All values exactly k edges from the node holding target_val. Sorted."""
    return TODO


def lca(root, p, q):
    """LC 236. p and q are values present in the tree. Return the NODE."""
    return TODO


def all_paths(root):
    """LC 257. All root-to-leaf paths as 'a->b->c' strings, any order."""
    return TODO


def is_subtree(root, sub):
    """LC 572. Does root contain a subtree structurally identical to sub?"""
    return TODO


# ------------------------------------------------------------ checker

CASES = {
    "rob": ("t", [
        ([3,2,3,None,3,None,1],  7),
        ([3,4,5,1,3,None,1],     9),
        ([],                     0),
        ([1],                    1),
        ([4,1,None,2,None,3],    7),
    ]),
    "width": ("t", [
        ([1,3,2,5,3,None,9],              4),
        ([1,3,2,5,None,None,9,6,None,7],  7),
        ([1,3,None,5,3],                  2),
        ([1,3,2,5],                       2),
        ([1],                             1),
        ([1,1,1,1,1,1,1],                 4),
    ]),
    "path_sum_iii": ("t+k", [
        (([10,5,-3,3,2,None,11,3,-2,None,1], 8),          3),
        (([5,4,8,11,None,13,4,7,2,None,None,5,1], 22),    3),
        (([1,None,2,None,3,None,4,None,5], 3),            2),
        (([], 0),                                          0),
        (([-1,-1,-1], 0),                                  0),   # the undo test
        (([0,1,1], 1),                                     4),
    ]),
    "distance_k": ("t+pq", [
        (([3,5,1,6,2,0,8,None,None,7,4], 5, 2), [1,4,7]),
        (([1], 1, 3),                            []),
        (([3,5,1,6,2,0,8,None,None,7,4], 5, 0), [5]),
        (([0,1,None,3,2], 2, 1),                 [1]),
    ]),
    "lca": ("t+pq", [
        (([3,5,1,6,2,0,8,None,None,7,4], 5, 1), 3),
        (([3,5,1,6,2,0,8,None,None,7,4], 5, 4), 5),
        (([3,5,1,6,2,0,8,None,None,7,4], 7, 4), 2),
        (([1,2], 1, 2),                          1),
    ]),
    "all_paths": ("t", [
        ([1,2,3,None,5],  ["1->2->5","1->3"]),
        ([1],             ["1"]),
        ([1,2],           ["1->2"]),
        ([],              []),
    ]),
    "is_subtree": ("t+t", [
        (([3,4,5,1,2], [4,1,2]),                                    True),
        (([3,4,5,1,2,None,None,None,None,0], [4,1,2]),              False),
        (([1,1], [1]),                                              True),
        (([1,2], [12]),                                             False),   # delimiter test
        (([1], [1]),                                                True),
    ]),
}
RETURNS_NODE = {"lca"}
SORTED_CMP  = {"all_paths"}


def main():
    passed = 0
    for name, (kind, cases) in CASES.items():
        fn = globals()[name]
        try:
            probe = (fn(build([1,2,3]), 1) if kind == "t+k" else
                     fn(build([1,2,3]), 2, 3) if kind == "t+pq" else
                     fn(build([1,2,3]), build([2])) if kind == "t+t" else
                     fn(build([1,2,3])))
        except Exception:
            probe = None
        if probe is TODO:
            print(f"  ....  {name:14} not written yet"); continue
        bad = None
        for case in cases:
            if kind == "t":
                arr, want = case; args = (build(arr),)
            elif kind == "t+k":
                (arr, k), want = case; args = (build(arr), k)
            elif kind == "t+t":
                (arr, b), want = case; args = (build(arr), build(b))
            else:
                (arr, p, q), want = case; args = (build(arr), p, q)
            try:
                got = fn(*args)
                if name in RETURNS_NODE: got = got.val if got is not None else None
                if name in SORTED_CMP:   got = sorted(got); want = sorted(want)
            except Exception as e:
                bad = (case[0], f"{type(e).__name__}: {e}", want); break
            if got != want:
                bad = (case[0], got, want); break
        if bad is None:
            passed += 1; print(f"  PASS  {name:14} all {len(cases)} cases")
        else:
            arg, got, want = bad
            print(f"  FAIL  {name:14} {str(arg)[:32]:34} got {got}   want {want}")
    print(f"\n  {passed}/7 passed", "— Block 6 clear." if passed == 7 else "— keep going.")


if __name__ == "__main__":
    main()
