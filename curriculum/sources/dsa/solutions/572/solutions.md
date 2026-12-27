# 572. Subtree of Another Tree: solutions

[LeetCode 572](https://leetcode.com/problems/subtree-of-another-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Serialise every subtree of root and compare with subRoot's serialisation.

**Complexity.** Time O(m·n), space O(m·n) worst case [Certain].

```python
class Solution:
    def isSubtree(self, root: Optional[TreeNode], subRoot: Optional[TreeNode]) -> bool:
        def ser(node):
            out, stack = [], [node]
            while stack:
                x = stack.pop()
                if x is None:
                    out.append("#")
                else:
                    out.append(str(x.val))
                    stack += [x.right, x.left]
            return out

        target = ser(subRoot)
        stack = [root]
        while stack:
            x = stack.pop()
            if x:
                if ser(x) == target:
                    return True
                stack += [x.left, x.right]
        return False
```

## Approach 1: Same-tree check at every node
**Idea.** Walk root; at each node run the Same Tree comparison against subRoot, which stops at the first difference. Taught on Days 15 and 16.

**Why it works.** subRoot is a subtree exactly when it equals the subtree rooted at some node; every node is tried [Certain].

**Complexity.** Time O(m·n) worst case (often much less thanks to early exits), space O(h) [Certain].

```python
class Solution:
    def isSubtree(self, root: Optional[TreeNode], subRoot: Optional[TreeNode]) -> bool:
        def same(a, b):
            if a is None or b is None:
                return a is b
            return a.val == b.val and same(a.left, b.left) and same(a.right, b.right)

        stack = [root]
        while stack:
            x = stack.pop()
            if x:
                if x.val == subRoot.val and same(x, subRoot):
                    return True
                stack += [x.left, x.right]
        return False
```

## Approach 2: Preorder strings with markers and a substring search
**Idea.** Serialise both trees in preorder with a marker for every missing child and a separator before every value; subRoot is a subtree exactly when its string occurs in root's string.

**Why it works.** With markers, a preorder string determines the tree. A subtree's string is a contiguous block of the full string; the leading separator stops `2` from matching inside `12`. Conversely, an occurrence starting at a value token must be a full subtree, because the marked preorder of a tree is a complete encoding that cannot end early [Certain].

**Complexity.** Time O(m + n) for the strings plus the search (Python's `in` is fast in practice; KMP would guarantee linear time), space O(m + n) [Certain].

```python
class Solution:
    def isSubtree(self, root: Optional[TreeNode], subRoot: Optional[TreeNode]) -> bool:
        def ser(node):
            out, stack = [], [node]
            while stack:
                x = stack.pop()
                if x is None:
                    out.append(",#")
                else:
                    out.append("," + str(x.val))
                    stack += [x.right, x.left]
            return "".join(out)

        return ser(subRoot) in ser(root)
```

## Approach 3: Intern subtrees as integer ids
**Idea.** Give each distinct (value, left id, right id) triple an integer, bottom-up, with one shared dictionary; compare ids. Hashing is taught on Day 3.

**Why it works.** By induction on height, two subtrees get the same id exactly when they are identical: equal triples mean equal values and identical children. The dictionary never collides because it compares the triples themselves [Certain].

**Complexity.** Time O(m + n) expected (dictionary operations), space O(m + n) [Certain].

```python
class Solution:
    def isSubtree(self, root: Optional[TreeNode], subRoot: Optional[TreeNode]) -> bool:
        ids = {}

        def ids_of(top):
            seen = []
            sig = {None: 0}
            stack = [(top, False)]
            while stack:
                x, done = stack.pop()
                if x is None:
                    continue
                if done:
                    key = (x.val, sig[x.left], sig[x.right])
                    sig[x] = ids.setdefault(key, len(ids) + 1)
                    seen.append(sig[x])
                else:
                    stack += [(x, True), (x.right, False), (x.left, False)]
            return sig[top], seen

        target, _ = ids_of(subRoot)
        _, all_ids = ids_of(root)
        return target in all_ids
```

## Interview choice
Approach 1 [Likely] first; then Approach 2 or 3 if asked to beat O(m·n). Mention the `12` versus `2` trap for Approach 2.
