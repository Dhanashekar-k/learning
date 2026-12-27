# 297. Serialize and Deserialize Binary Tree: solutions

[LeetCode 297](https://leetcode.com/problems/serialize-and-deserialize-binary-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The checker builds a tree, runs `deserialize(serialize(tree))` and compares the result with the original, on random trees, edge cases and 10^4-node trees.

## Brute force
**Idea.** Nested tuples written with `repr`, read back with `ast.literal_eval`.

**Complexity.** Time O(n), space O(n); the parser's nesting limit makes it fail on deep trees (it is not timed) [Certain].

```python
import ast

class Codec:
    def serialize(self, root):
        def enc(x):
            return None if x is None else (x.val, enc(x.left), enc(x.right))
        return repr(enc(root))

    def deserialize(self, data):
        def dec(t):
            return None if t is None else TreeNode(t[0], dec(t[1]), dec(t[2]))
        return dec(ast.literal_eval(data))
```

## Approach 1: Marked preorder, iterative both ways
**Idea.** Preorder tokens with `#` for missing children; decode with an explicit stack. Traversals are taught on Days 15 to 17.

**Why it works.** In marked preorder each node token is followed by its left subtree's encoding, then its right subtree's. While decoding, the stack holds nodes still waiting for a child together with which side comes next; each token fills the next pending slot, exactly mirroring the encoder's order [Certain].

**Complexity.** Time O(n), space O(n); no recursion [Certain].

```python
class Codec:
    def serialize(self, root):
        out, stack = [], [root]
        while stack:
            x = stack.pop()
            if x is None:
                out.append("#")
            else:
                out.append(str(x.val))
                stack += [x.right, x.left]
        return ",".join(out)

    def deserialize(self, data):
        tokens = data.split(",")
        if tokens[0] == "#":
            return None
        root = TreeNode(int(tokens[0]))
        stack = [[root, 0]]                       # node and how many children have been filled
        for tok in tokens[1:]:
            node = None if tok == "#" else TreeNode(int(tok))
            parent = stack[-1]
            if parent[1] == 0:
                parent[0].left = node
            else:
                parent[0].right = node
            parent[1] += 1
            if parent[1] == 2:
                stack.pop()
            if node:
                stack.append([node, 0])
        return root
```

## Approach 2: Marked preorder, recursive decoding with an iterator
**Idea.** The same format, decoded by a recursive `build` that pulls tokens from a shared iterator.

**Why it works.** Each call consumes exactly the tokens of one subtree, as argued above [Certain].

**Complexity.** Time O(n), space O(h) stack (a 10^4 path exceeds Python's default limit; LeetCode's is [Unclear]) [Certain].

```python
class Codec:
    def serialize(self, root):
        out = []

        def enc(x):
            if x is None:
                out.append("#")
                return
            out.append(str(x.val))
            enc(x.left)
            enc(x.right)

        enc(root)
        return ",".join(out)

    def deserialize(self, data):
        it = iter(data.split(","))

        def build():
            tok = next(it)
            if tok == "#":
                return None
            node = TreeNode(int(tok))
            node.left = build()
            node.right = build()
            return node

        return build()
```

## Approach 3: Level order (the LeetCode display format)
**Idea.** BFS writing `#` for missing children; decode by attaching children to queued nodes in order.

**Why it works.** Each non-null node in BFS order owns the next two tokens as its children, in both directions of the conversion [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import deque

class Codec:
    def serialize(self, root):
        out, q = [], deque([root])
        while q:
            x = q.popleft()
            if x is None:
                out.append("#")
            else:
                out.append(str(x.val))
                q.append(x.left)
                q.append(x.right)
        return ",".join(out)

    def deserialize(self, data):
        tokens = data.split(",")
        if tokens[0] == "#":
            return None
        root = TreeNode(int(tokens[0]))
        q, i = deque([root]), 1
        while q:
            node = q.popleft()
            for side in ("left", "right"):
                if tokens[i] != "#":
                    child = TreeNode(int(tokens[i]))
                    setattr(node, side, child)
                    q.append(child)
                i += 1
        return root
```

## Interview choice
Approach 2 [Likely] for clarity; switch to Approach 1 or 3 if recursion depth is raised as a concern.
