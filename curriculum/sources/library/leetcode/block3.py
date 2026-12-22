"""
BLOCK 3 — BFS and levels.  Run:  python3 block3.py

Six functions, one template. The only thing that changes is what you do with `level`.

  level_order        LC 102   the template
  level_order_bottom LC 107   reverse the result
  zigzag             LC 103   reverse alternate LEVELS (not the queue)
  right_side_view    LC 199   last of each level
  right_side_view_dfs LC 199  same answer, root->right->left, depth == len(res)
  largest_values     LC 515   max per level
"""
from collections import deque
from tree import TreeNode, build

TODO = object()


def level_order(root):
    """LC 102 -> [[3],[9,20],[15,7]]"""
    return TODO


def level_order_bottom(root):
    """LC 107 -> [[15,7],[9,20],[3]]"""
    return TODO


def zigzag(root):
    """LC 103. Level 0 left-to-right, level 1 right-to-left, alternating."""
    return TODO


def right_side_view(root):
    """LC 199, BFS. The last node of every level."""
    return TODO


def right_side_view_dfs(root):
    """LC 199, DFS. O(h) space instead of O(w). Visit RIGHT before LEFT."""
    return TODO


def largest_values(root):
    """LC 515. Max value on each level. Watch the identity element."""
    return TODO


# ------------------------------------------------------------ checker

CASES = {
    "level_order": [
        ([3,9,20,None,None,15,7], [[3],[9,20],[15,7]]),
        ([],                      []),
        ([1],                     [[1]]),
        ([1,2,3,4,5,6,7],         [[1],[2,3],[4,5,6,7]]),
        ([1,None,2,None,3],       [[1],[2],[3]]),
        (list(range(1,16)),       [[1],[2,3],[4,5,6,7],[8,9,10,11,12,13,14,15]]),
    ],
    "level_order_bottom": [
        ([3,9,20,None,None,15,7], [[15,7],[9,20],[3]]),
        ([],                      []),
        ([1],                     [[1]]),
        ([1,2,3,4,5,6,7],         [[4,5,6,7],[2,3],[1]]),
    ],
    "zigzag": [
        ([3,9,20,None,None,15,7], [[3],[20,9],[15,7]]),
        ([1,2,3,4,5,6,7],         [[1],[3,2],[4,5,6,7]]),
        ([],                      []),
        ([1],                     [[1]]),
        (list(range(1,16)),       [[1],[3,2],[4,5,6,7],[15,14,13,12,11,10,9,8]]),
    ],
    "right_side_view": [
        ([1,2,3,None,5,None,4],   [1,3,4]),
        ([1,None,3],              [1,3]),
        ([],                      []),
        ([1,2],                   [1,2]),
        ([1,2,3,4],               [1,3,4]),
    ],
    "largest_values": [
        ([1,3,2,5,3,None,9],      [1,3,9]),
        ([-1,-2,-3],              [-1,-2]),
        ([],                      []),
        ([1],                     [1]),
    ],
}
CASES["right_side_view_dfs"] = CASES["right_side_view"]


def main():
    passed = 0
    for name, cases in CASES.items():
        fn = globals()[name]
        if fn(build([1, 2, 3])) is TODO:
            print(f"  ....  {name:20} not written yet"); continue
        bad = None
        for arr, want in cases:
            try:
                got = fn(build(arr))
            except Exception as e:
                bad = (arr, f"{type(e).__name__}: {e}", want); break
            if got != want:
                bad = (arr, got, want); break
        if bad is None:
            passed += 1; print(f"  PASS  {name:20} all {len(cases)} trees")
        else:
            arr, got, want = bad
            print(f"  FAIL  {name:20} {str(arr)[:32]:34} got {got}   want {want}")
    print(f"\n  {passed}/6 passed", "— Block 3 clear." if passed == 6 else "— keep going.")


if __name__ == "__main__":
    main()
