# 133. Clone Graph: solutions

[LeetCode 133](https://leetcode.com/problems/clone-graph/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

LeetCode supplies the class `Node(val, neighbors)`; the code below uses it as given.

## Brute force
**Idea.** Collect all nodes, make one copy per node, then wire neighbour lists.

**Complexity.** Time O(V + E), space O(V) [Certain].

```python
class Solution:
    def cloneGraph(self, node: Optional['Node']) -> Optional['Node']:
        if node is None:
            return None
        nodes, stack, seen = [], [node], {node}
        while stack:
            x = stack.pop()
            nodes.append(x)
            for y in x.neighbors:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        copy = {x: Node(x.val) for x in nodes}
        for x in nodes:
            copy[x].neighbors = [copy[y] for y in x.neighbors]
        return copy[node]
```

## Approach 1: One iterative traversal with an original-to-copy map
**Idea.** Copy on discovery; wire edges when a node is processed. Graph traversal is taught on Days 22 to 24.

**Why it works.** Every node is discovered exactly once (the map is the visited set) and processed exactly once, at which point its neighbour list is copied in order using the map. So each copy's list mirrors the original's [Certain].

**Complexity.** Time O(V + E), space O(V) [Certain].

```python
class Solution:
    def cloneGraph(self, node: Optional['Node']) -> Optional['Node']:
        if node is None:
            return None
        copy = {node: Node(node.val)}
        stack = [node]
        while stack:
            x = stack.pop()
            for y in x.neighbors:
                if y not in copy:
                    copy[y] = Node(y.val)
                    stack.append(y)
                copy[x].neighbors.append(copy[y])
        return copy[node]
```

## Approach 2: Recursive DFS with memoisation
**Idea.** `clone(x)` returns the existing copy if there is one; otherwise it creates the copy, records it, then clones each neighbour.

**Why it works.** Recording the copy before recursing breaks cycles: a revisit returns the copy under construction [Certain].

**Complexity.** Time O(V + E), space O(V) stack [Certain].

```python
class Solution:
    def cloneGraph(self, node: Optional['Node']) -> Optional['Node']:
        copy = {}

        def clone(x):
            if x in copy:
                return copy[x]
            c = Node(x.val)
            copy[x] = c
            c.neighbors = [clone(y) for y in x.neighbors]
            return c

        return clone(node) if node else None
```

## Interview choice
Approach 2 [Likely] for brevity; stress that the copy is recorded before recursing.
