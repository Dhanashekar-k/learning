"""
BLOCK 5 — construction and serialization.  Run:  python3 block5.py

Five functions. One question underneath all of them:
    what information is enough to pin down a tree's SHAPE?

  build_tree      LC 105   preorder + inorder.  LEFT before RIGHT.
  build_tree_106  LC 106   inorder + postorder. Backwards, RIGHT before LEFT.
  sorted_to_bst   LC 108   the middle element is the root
  serialize       LC 297   preorder + null sentinels
  deserialize     LC 297   one shared cursor
"""
from tree import TreeNode, build, dump, bst_from, perfect, chain

TODO = object()


def build_tree(preorder, inorder):
    """LC 105. Values are distinct (the constraints say so, and it matters)."""
    return TODO


def build_tree_106(inorder, postorder):
    """LC 106. Mirror of 105 in every respect."""
    return TODO


def sorted_to_bst(nums):
    """LC 108. nums is sorted ascending. Any height-balanced BST is accepted."""
    return TODO


def serialize(root):
    """LC 297. Return a string. Any encoding you like, as long as deserialize inverts it."""
    return TODO


def deserialize(data):
    """LC 297. Must invert YOUR serialize."""
    return TODO


# ------------------------------------------------------------ checker

TREES = [
    [3, 9, 20, None, None, 15, 7],
    [1, 2, 3, 4, 5, None, 6],
    [],
    [1],
    [1, 2],
    [1, None, 2],
    [5, 3, 8, 1, 4, 7, 9],
    [1, 2, 3, None, None, 4, 5],
]
EXTRA_SER = [[-1, -2, -3], [0], [12, 3], [1000, -1000], [1, None, 2, None, 3]]


def pre(n):  return [] if not n else [n.val] + pre(n.left) + pre(n.right)
def ino(n):  return [] if not n else ino(n.left) + [n.val] + ino(n.right)
def post(n): return [] if not n else post(n.left) + post(n.right) + [n.val]


def main():
    passed = 0

    for name, fn, mk in (
        ("build_tree",     build_tree,     lambda t: (pre(t), ino(t))),
        ("build_tree_106", build_tree_106, lambda t: (ino(t), post(t))),
    ):
        if fn([1], [1]) is TODO:
            print(f"  ....  {name:16} not written yet"); continue
        bad = None
        for arr in TREES:
            t = build(arr)
            try:
                got = dump(fn(*mk(t)))
            except Exception as e:
                bad = (arr, f"{type(e).__name__}: {e}"); break
            if got != dump(t):
                bad = (arr, got); break
        if bad is None:
            passed += 1; print(f"  PASS  {name:16} all {len(TREES)} trees")
        else:
            print(f"  FAIL  {name:16} {str(bad[0]):32} got {bad[1]}")

    if sorted_to_bst([1]) is TODO:
        print(f"  ....  {'sorted_to_bst':16} not written yet")
    else:
        bad = None
        for nums in ([-10, -3, 0, 5, 9], [], [1], [1, 3], list(range(15)), list(range(1000))):
            try:
                t = sorted_to_bst(nums)
            except Exception as e:
                bad = (nums, f"{type(e).__name__}: {e}"); break
            if ino(t) != nums:
                bad = (nums, f"in-order {ino(t)[:12]} != input"); break
            # height must be minimal
            n, h, lo = len(nums), -1, 0
            def height(x): return -1 if not x else 1 + max(height(x.left), height(x.right))
            h = height(t)
            while (2 ** (lo + 1) - 1) < n: lo += 1
            if n and h != lo:
                bad = (nums, f"height {h}, minimum possible is {lo} — not balanced"); break
        if bad is None:
            passed += 1; print(f"  PASS  {'sorted_to_bst':16} in-order and height both correct")
        else:
            print(f"  FAIL  {'sorted_to_bst':16} {str(bad[0])[:30]:32} {bad[1]}")

    try:
        _unwritten = serialize(build([1])) is TODO
    except Exception:
        _unwritten = True
    if _unwritten:
        print(f"  ....  {'serialize/deser':16} not written yet")
    else:
        bad = None
        for arr in TREES + EXTRA_SER:
            t = build(arr)
            try:
                s = serialize(t)
                if not isinstance(s, str):
                    bad = (arr, f"serialize returned {type(s).__name__}, must be str"); break
                got = dump(deserialize(s))
            except Exception as e:
                bad = (arr, f"{type(e).__name__}: {e}"); break
            if got != dump(t):
                bad = (arr, f"round-tripped to {got}"); break
        if bad is None:
            passed += 1
            big = perfect(9)
            print(f"  PASS  {'serialize/deser':16} round-trips {len(TREES)+len(EXTRA_SER)} trees "
                  f"(1023-node tree -> {len(serialize(big))} chars)")
        else:
            print(f"  FAIL  {'serialize/deser':16} {str(bad[0]):32} {bad[1]}")

    print(f"\n  {passed}/4 passed", "— Block 5 clear." if passed == 4 else "— keep going.")


if __name__ == "__main__":
    main()
