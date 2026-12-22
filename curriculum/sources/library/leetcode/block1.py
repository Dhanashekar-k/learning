"""
BLOCK 1 — the frame and the three shapes.  Run:  python3 block1.py

Eight functions, three shapes:
    bottom-up   : max_depth, invert, is_same, is_symmetric, min_depth
    top-down    : has_path_sum
    widened     : is_balanced
    accumulator : diameter

Before you write each one, SAY OUT LOUD:
    down  — what does my parent have to tell me?
    up    — what does my parent need from me?
    base  — what do I return for the empty tree?

The checker shows the first input you got wrong. It does not contain the answers.
"""
from tree import TreeNode, build, dump

TODO = object()


# ------------------------------------------------------------ 1. LC 104
def max_depth(root):
    """Nodes on the longest root-to-leaf path. Empty -> 0, single node -> 1."""
    return TODO


# ------------------------------------------------------------ 2. LC 226
def invert(root):
    """Mirror the tree in place and return the root."""
    return TODO


# ------------------------------------------------------------ 3. LC 100
def is_same(p, q):
    """Same values AND same structure. Contract is over a PAIR."""
    return TODO


# ------------------------------------------------------------ 4. LC 101
def is_symmetric(root):
    """Is the tree its own mirror image?"""
    return TODO


# ------------------------------------------------------------ 5. LC 111
def min_depth(root):
    """Nodes on the shortest root-to-LEAF path. A one-child node is not a leaf."""
    return TODO


# ------------------------------------------------------------ 6. LC 112
def has_path_sum(root, target):
    """Is there a root-to-LEAF path whose values sum to target?"""
    return TODO


# ------------------------------------------------------------ 7. LC 110
def is_balanced(root):
    """Every node: |height(left) - height(right)| <= 1. One pass, no repeated height()."""
    return TODO


# ------------------------------------------------------------ 8. LC 543
def diameter(root):
    """Longest path between ANY two nodes, counted in EDGES. It need not pass the root."""
    return TODO


# ------------------------------------------------------------ checker

CASES = {
    "max_depth": (1, [
        (([3,9,20,None,None,15,7],),                    3),
        (([],),                                          0),
        (([1],),                                         1),
        (([1,2],),                                       2),
        (([1,None,2,None,3],),                           3),
    ]),
    "invert": (1, [
        (([4,2,7,1,3,6,9],),          [4,7,2,9,6,3,1]),
        (([2,1,3],),                  [2,3,1]),
        (([],),                       []),
        (([1,2],),                    [1,None,2]),
        (([1,2,3,4],),                [1,3,2,None,None,None,4]),
    ]),
    "is_same": (2, [
        (([1,2,3],[1,2,3]),           True),
        (([1,2],[1,None,2]),          False),
        (([1,2,1],[1,1,2]),           False),
        (([],[]),                     True),
        (([],[1]),                    False),
    ]),
    "is_symmetric": (1, [
        (([1,2,2,3,4,4,3],),          True),
        (([1,2,2,None,3,None,3],),    False),
        (([1],),                      True),
        (([],),                       True),
        (([1,2,2],),                  True),
    ]),
    "min_depth": (1, [
        (([3,9,20,None,None,15,7],),                     2),
        (([2,None,3,None,4,None,5,None,6],),             5),   # the one-child trap
        (([],),                                           0),
        (([1],),                                          1),
        (([1,2],),                                        2),
    ]),
    "has_path_sum": ("tree+int", [
        (([5,4,8,11,None,13,4,7,2,None,None,None,1], 22), True),
        (([1,2,3], 5),                                    False),
        (([], 0),                                         False),
        (([1,2], 1),                                      False),   # root is not a leaf
        (([1,-2,-3], -1),                                 True),
    ]),
    "is_balanced": (1, [
        (([3,9,20,None,None,15,7],),                     True),
        (([1,2,2,3,3,None,None,4,4],),                   False),
        (([],),                                          True),
        (([1,2,3,4,5,None,None,6],),                     False),  # both children balanced, root is not
        (([1,2],),                                       True),
    ]),
    "diameter": (1, [
        (([1,2,3,4,5],),                                 3),
        (([1,2],),                                       1),
        (([1],),                                         0),
        (([1,None,2,3,4,5,None,None,6],),                4),   # longest path misses the root
        (([],),                                          0),
    ]),
}
RETURNS_TREE = {"invert"}


def main():
    passed = 0
    for name, (kind, cases) in CASES.items():
        fn = globals()[name]
        probe = fn(build([1, 2, 3]), 6) if kind == "tree+int" else (
                fn(build([1, 2]), build([1, 2])) if kind == 2 else fn(build([1, 2, 3])))
        if probe is TODO:
            print(f"  ....  {name:14} not written yet"); continue
        bad = None
        for args, want in cases:
            if kind == 2:
                built = (build(args[0]), build(args[1]))
            elif kind == "tree+int":
                built = (build(args[0]), args[1])
            else:
                built = (build(args[0]),)
            try:
                got = fn(*built)
                if name in RETURNS_TREE:
                    got = dump(got)
            except Exception as e:
                bad = (args, f"{type(e).__name__}: {e}", want); break
            if got != want:
                bad = (args, got, want); break
        if bad is None:
            passed += 1
            print(f"  PASS  {name:14} all {len(cases)} cases")
        else:
            args, got, want = bad
            shown = str(args[0]) if len(args) == 1 else str(list(args))
            print(f"  FAIL  {name:14} {shown:38} got {got!r}   want {want!r}")
    print(f"\n  {passed}/8 passed", "— Block 1 clear." if passed == 8 else "— keep going.")


if __name__ == "__main__":
    main()
