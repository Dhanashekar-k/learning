# Requirements needed to construct a unique BT: solutions

[Requirements needed to construct a unique BT (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/requirements-needed-to-construct-a-unique-bt?category=construction-problems&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Check injectivity over all small labelled trees.

**Complexity.** Time constant, space constant [Certain].

```python
class Solution:
    def uniqueBinaryTree(self, a: int, b: int) -> bool:
        from itertools import permutations

        def shapes(n):
            if n == 0:
                return [None]
            out = []
            for k in range(n):
                for l in shapes(k):
                    for r in shapes(n - 1 - k):
                        out.append((l, r))
            return out

        def trav(t, labels, kind):
            res, it = [], iter(labels)

            def build(s):
                if s is None:
                    return None
                return [next(it), build(s[0]), build(s[1])]   # preorder labelling

            def walk(x):
                if x is None:
                    return
                if kind == 1:
                    res.append(x[0])
                walk(x[1])
                if kind == 2:
                    res.append(x[0])
                walk(x[2])
                if kind == 3:
                    res.append(x[0])

            walk(build(t))
            return tuple(res)

        for n in range(1, 4):
            seen = {}
            for s in shapes(n):
                for labels in permutations(range(n)):
                    key = (trav(s, labels, a), trav(s, labels, b))
                    tid = (s, labels)
                    if key in seen and seen[key] != tid:
                        return False
                    seen[key] = tid
        return True
```

## Approach 1: The inorder rule
**Idea.** Inorder plus preorder or postorder determines the tree; nothing else does.

**Why it works.** Preorder (or postorder) names the root, and inorder splits the remaining values into the left and right subtrees, so recursion rebuilds a unique tree. Without inorder, a root with one child gives the same preorder and postorder whether the child is left or right; and two copies of one traversal add nothing [Certain].

**Complexity.** Time O(1), space O(1) [Certain].

```python
class Solution:
    def uniqueBinaryTree(self, a: int, b: int) -> bool:
        return a != b and 2 in (a, b)
```

## Interview choice
Approach 1 with the one-child counterexample [Likely].
