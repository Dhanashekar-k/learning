"""
BLOCK 2 — iterative traversals.  Run:  python3 block2.py

Four things. The first is the one to own; the other three fall out of it.

  inorder_iter   LC 94    the template. `while cur or stack`.
  preorder_iter  LC 144   push RIGHT first, so LEFT pops first.
  postorder_iter LC 145   preorder with the pushes swapped, then reversed.
  BSTIterator    LC 173   the inorder loop, cut in half.
"""

from tree import TreeNode, build, bst_from, perfect, chain

TODO = object()


def inorder_iter(root):
    """LC 94, iterative. Left, node, right."""
    res = []
    stack = []
    cur = root

    while cur or stack:
        while cur:
            stack.append(cur)
            cur = cur.left
        cur = stack.pop()
        res.append(cur.val)
        cur = cur.right

    return res


def preorder_iter(root):
    """LC 144, iterative. Node, left, right."""
    return TODO


def postorder_iter(root):
    """LC 145, iterative. Left, right, node."""
    return TODO


class BSTIterator:
    """LC 173. next() amortized O(1), O(h) space. Do NOT flatten the tree in __init__."""

    def __init__(self, root):
        self.todo = TODO
        raise NotImplementedError

    def hasNext(self):
        raise NotImplementedError

    def next(self):
        raise NotImplementedError


# ------------------------------------------------------------ checker

TREES = [
    [1, 2, 3, 4, 5, None, 6],
    [],
    [1],
    [1, 2],
    [1, None, 2],
    [5, 3, 8, 1, 4, 7, 9],
    [3, 9, 20, None, None, 15, 7],
]
EXPECTED = {
    "inorder_iter": [
        [4, 2, 5, 1, 3, 6],
        [],
        [1],
        [2, 1],
        [1, 2],
        [1, 3, 4, 5, 7, 8, 9],
        [9, 3, 15, 20, 7],
    ],
    "preorder_iter": [
        [1, 2, 4, 5, 3, 6],
        [],
        [1],
        [1, 2],
        [1, 2],
        [5, 3, 1, 4, 8, 7, 9],
        [3, 9, 20, 15, 7],
    ],
    "postorder_iter": [
        [4, 5, 2, 6, 3, 1],
        [],
        [1],
        [2, 1],
        [2, 1],
        [1, 4, 3, 7, 9, 8, 5],
        [9, 15, 7, 20, 3],
    ],
}


def check_iterator():
    """Drains the iterator; also checks it is LAZY (no full flatten in __init__)."""
    for arr in ([7, 3, 15, None, None, 9, 20], [1], [2, 1, 3]):
        t = build(arr)
        it = BSTIterator(t)
        out = []
        while it.hasNext():
            out.append(it.next())
        want = sorted(v for v in arr if v is not None)
        if out != want:
            return f"{arr}: drained {out}, want {want}"
    # laziness: after construction the object must not already hold every value
    big = perfect(12)  # 8191 nodes, height 13
    it = BSTIterator(big)
    held = sum(len(v) for v in vars(it).values() if isinstance(v, (list, tuple)))
    if held > 100:
        return f"__init__ stored {held} nodes — that is a flatten, not O(h). Push only the left spine."
    return None


def main():
    passed = 0
    for name in ("inorder_iter", "preorder_iter", "postorder_iter"):
        fn = globals()[name]
        if fn(build([1, 2, 3])) is TODO:
            print(f"  ....  {name:16} not written yet")
            continue
        bad = None
        for arr, want in zip(TREES, EXPECTED[name]):
            try:
                got = fn(build(arr))
            except Exception as e:
                bad = (arr, f"{type(e).__name__}: {e}", want)
                break
            if got != want:
                bad = (arr, got, want)
                break
        if bad is None:
            passed += 1
            print(f"  PASS  {name:16} all {len(TREES)} trees")
        else:
            arr, got, want = bad
            print(f"  FAIL  {name:16} {str(arr):30} got {got}   want {want}")

    try:
        err = check_iterator()
    except NotImplementedError:
        print(f"  ....  {'BSTIterator':16} not written yet")
        err = "skip"
    except Exception as e:
        err = f"{type(e).__name__}: {e}"
    if err is None:
        passed += 1
        print(f"  PASS  {'BSTIterator':16} drains correctly, and is lazy")
    elif err != "skip":
        print(f"  FAIL  {'BSTIterator':16} {err}")

    print(
        f"\n  {passed}/4 passed", "— Block 2 clear." if passed == 4 else "— keep going."
    )


if __name__ == "__main__":
    main()
