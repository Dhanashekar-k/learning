"""
BLOCK 0 — warm-up set. Write the six functions. Then run:  python3 block0.py

Rules:
  - blank editor, no autocomplete help, no looking at 05-trees-foundations.md
  - 20 minutes for all six
  - each one is the same three-line frame: base case, recurse both sides, combine

The checker tells you pass/fail and the first input you got wrong.
It does NOT contain the answers.
"""

from tree import TreeNode, build

TODO = object()  # leave this as the body until you write the function


# ---------------------------------------------------------------- write these


def count(node):
    """Number of nodes in the tree."""
    if not node:
        return 0

    return 1 + count(node.left) + count(node.right)


def leaves(node):
    """Number of leaves (nodes with no children)."""
    if not node:
        return 0

    if not node.right and not node.left:
        return 1

    return leaves(node.right) + leaves(node.left)


def total(node):
    """Sum of all values."""
    if not node:
        return 0

    return node.val + total(node.left) + total(node.right)


def biggest(node):
    """Largest value. Think hard about what to return for the empty tree."""
    if not node:
        return NEG_INF
    return max(node.val, biggest(node.left), biggest(node.right))


def depth(node):
    """LC 104 convention: 0 for empty, 1 for a single node."""
    if not node:
        return 0
    if not node.right and not node.left:
        return 1

    return 1 + max(depth(node.right), depth(node.left))


def is_symmetric(root):
    """LC 101. Hint: the contract is over a PAIR of nodes, not one."""
    if not root:
        return True

    def mirror(left, right):
        if not left and not right:
            return True
        if not left or not right:
            return False

        return (
            left.val == right.val
            and mirror(left.left, right.right)
            and mirror(left.right, right.left)
        )

    return mirror(root.left, root.right)


# ---------------------------------------------------------------- checker

NEG_INF = float("-inf")
EXPECTED = [
    # array,                        count leaves  total  biggest depth  symmetric
    ([1, 2, 3, 4, 5], 5, 3, 15, 5, 3, False),
    ([], 0, 0, 0, NEG_INF, 0, True),
    ([1], 1, 1, 1, 1, 1, True),
    ([1, None, 2, None, 3], 3, 1, 6, 3, 3, False),
    ([1, 2, 2, 3, 4, 4, 3], 7, 4, 19, 4, 3, True),
    ([-5, -3, -8], 3, 2, -16, -3, 2, False),
    ([1, 2, 2, None, 3, None, 3], 5, 2, 11, 3, 3, False),
    ([1, 2, 3, None, None, 4, 5], 5, 3, 15, 5, 3, False),
    ([0], 1, 1, 0, 0, 1, True),
    ([1, None, 2], 2, 1, 3, 2, 2, False),
]
FUNCS = [
    ("count", 1),
    ("leaves", 2),
    ("total", 3),
    ("biggest", 4),
    ("depth", 5),
    ("is_symmetric", 6),
]


def main():
    passed = 0
    for name, col in FUNCS:
        fn = globals()[name]
        probe = fn(build([1, 2, 3]))
        if probe is TODO:
            print(f"  ....  {name:14} not written yet")
            continue
        bad = None
        for row in EXPECTED:
            arr, want = row[0], row[col]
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
            print(f"  PASS  {name:14} all {len(EXPECTED)} cases")
        else:
            arr, got, want = bad
            print(f"  FAIL  {name:14} {str(arr):30} got {got!r}   want {want!r}")
    print(
        f"\n  {passed}/6 passed", "— Block 0 clear." if passed == 6 else "— keep going."
    )


if __name__ == "__main__":
    main()
