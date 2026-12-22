"""
TREES — EXIT TEST.  Run:  python3 exit_test.py

Four items. No notes, no autocomplete, no LeetCode tab open.
The clock starts the moment you open this file.

  1. level_order        LC 102, cold                         target  4 min
  2. is_valid_bst       LC 98,  cold, BOTH ways              target  6 min
  3. KILLER             the tree that defeats the naive      target  1 min
                        local BST check -- as a list
  4. diameter -> 124    write 543, then convert it           target  3 min

Trees is NOT done until this prints 4/4.
"""
import time
from tree import TreeNode, build, dump

START = time.time()
TODO = object()


# --- 1 ------------------------------------------------------------------
def level_order(root):
    """LC 102 -> [[3],[9,20],[15,7]]"""
    return TODO


# --- 2 ------------------------------------------------------------------
def is_valid_bst_bounds(root):
    """LC 98 via the min/max interval pushed down the path."""
    return TODO


def is_valid_bst_inorder(root):
    """LC 98 via in-order + a prev pointer."""
    return TODO


# --- 3 ------------------------------------------------------------------
# A tree that the naive local check (compare each node only to its two
# direct children) calls VALID but which is not a BST.
# Write it as a LeetCode level-order list, e.g. [1, None, 2, 3]
KILLER = None


# --- 4 ------------------------------------------------------------------
def diameter(root):
    """LC 543. Longest path between any two nodes, in EDGES."""
    return TODO


def max_path_sum(root):
    """LC 124. Now convert the function above -- three lines change."""
    return TODO


# ========================================================================

def naive_local(node):
    if not node: return True
    if node.left  and node.left.val  >= node.val: return False
    if node.right and node.right.val <= node.val: return False
    return naive_local(node.left) and naive_local(node.right)


def truth_bst(node, lo=float('-inf'), hi=float('inf')):
    if not node: return True
    if not (lo < node.val < hi): return False
    return truth_bst(node.left, lo, node.val) and truth_bst(node.right, node.val, hi)


CASES_102 = [
    ([3,9,20,None,None,15,7], [[3],[9,20],[15,7]]),
    ([],                      []),
    ([1],                     [[1]]),
    ([1,2,3,4,5,6,7],         [[1],[2,3],[4,5,6,7]]),
    ([1,None,2,None,3],       [[1],[2],[3]]),
]
CASES_98 = [
    ([2,1,3], True), ([5,1,4,None,None,3,6], False), ([5,4,6,None,None,3,7], False),
    ([3,None,4,2], False), ([], True), ([1,1], False),
    ([-2147483648], True), ([2147483647], True), ([10,5,15,None,None,6,20], False),
]
CASES_543 = [([1,2,3,4,5],3), ([1,2],1), ([1],0), ([],0),
             ([1,None,2,3,4,5,None,None,6],4), ([1,2,3,4,5,None,None,6,7],4)]
CASES_124 = [([1,2,3],6), ([-10,9,20,None,None,15,7],42), ([-3],-3), ([2,-1],2),
             ([-2,-1],-1), ([2,-1,-1,9,None,None,9],18), ([5,-1,3],8), ([0,-1,0],0)]


def run(label, fn, cases, target_min):
    if fn(build([1,2,3])) is TODO:
        print(f"  ....  {label:22} not written"); return False
    for arr, want in cases:
        try:
            got = fn(build(arr))
        except Exception as e:
            print(f"  FAIL  {label:22} {str(arr)[:30]:32} {type(e).__name__}: {e}"); return False
        if got != want:
            print(f"  FAIL  {label:22} {str(arr)[:30]:32} got {got}  want {want}"); return False
    print(f"  PASS  {label:22} all {len(cases)} cases")
    return True


def main():
    mins = (time.time() - START) / 60
    score = 0

    print("\n  ITEM 1 — LC 102 level order")
    score += run("level_order", level_order, CASES_102, 4)

    print("\n  ITEM 2 — LC 98, both ways")
    a = run("is_valid_bst_bounds",  is_valid_bst_bounds,  CASES_98, 3)
    b = run("is_valid_bst_inorder", is_valid_bst_inorder, CASES_98, 3)
    score += (a and b)

    print("\n  ITEM 3 — the counterexample")
    if KILLER is None:
        print("  ....  KILLER                 not written")
    else:
        t = build(KILLER)
        real, naive = truth_bst(t), naive_local(t)
        if real is False and naive is True:
            n = len([x for x in KILLER if x is not None])
            print(f"  PASS  KILLER                 {KILLER} — {n} nodes; naive says valid, it is not")
            score += 1
        elif real is True:
            print(f"  FAIL  KILLER                 {KILLER} IS a valid BST — it must not be")
        else:
            print(f"  FAIL  KILLER                 {KILLER} — the naive check already rejects it")

    print("\n  ITEM 4 — LC 543, then converted to LC 124")
    a = run("diameter",     diameter,     CASES_543, 1.5)
    b = run("max_path_sum", max_path_sum, CASES_124, 1.5)
    score += (a and b)

    print(f"\n  {'='*56}")
    print(f"  SCORE {score}/4      elapsed since opening the file: {mins:.1f} min   (target 14)")
    print("  " + ("TREES IS DONE." if score == 4 else "Not done. The failing item names the block to redo:"))
    if score < 4:
        print("     item 1 -> block3   item 2/3 -> block4   item 4 -> block1 + block7")
    print(f"  {'='*56}\n")


if __name__ == "__main__":
    main()
