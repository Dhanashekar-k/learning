# 1600. Throne Inheritance: solutions

[LeetCode 1600](https://leetcode.com/problems/throne-inheritance/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Apply the successor rule literally: the next heir after x is x's oldest child not yet in the order, else the next heir after x's parent; the king's parent ends the walk.

**Complexity.** Time O(n^2) per order query in the worst case, space O(n) [Certain].

```python
class ThroneInheritance:
    def __init__(self, kingName: str):
        self.king = kingName
        self.parent = {kingName: None}
        self.children = {kingName: []}
        self.dead = set()

    def birth(self, parentName: str, childName: str) -> None:
        self.parent[childName] = parentName
        self.children[childName] = []
        self.children[parentName].append(childName)

    def death(self, name: str) -> None:
        self.dead.add(name)

    def getInheritanceOrder(self) -> List[str]:
        order, seen = [self.king], {self.king}

        def successor(x):
            while x is not None:
                for c in self.children[x]:
                    if c not in seen:
                        return c
                x = self.parent[x]
            return None

        cur = successor(self.king)
        while cur is not None:
            order.append(cur)
            seen.add(cur)
            cur = successor(cur)
        return [x for x in order if x not in self.dead]
```

## Approach 1: Children lists plus iterative pre-order
**Idea.** The order is a pre-order walk with children in birth order. Tree DFS is taught on Day 16.

**Why it works.** The successor rule visits a person, then their oldest unvisited child; when a subtree is exhausted it climbs to the nearest ancestor with an unvisited child. That is exactly pre-order with children in birth order. Dead people stay in the tree so their descendants keep their place, and are only filtered from the output [Certain].

**Complexity.** Time O(1) per birth and death, O(n) per order query; space O(n) [Certain].

```python
class ThroneInheritance:
    def __init__(self, kingName: str):
        self.king = kingName
        self.children = {kingName: []}
        self.dead = set()

    def birth(self, parentName: str, childName: str) -> None:
        self.children[parentName].append(childName)
        self.children[childName] = []

    def death(self, name: str) -> None:
        self.dead.add(name)

    def getInheritanceOrder(self) -> List[str]:
        out, stack = [], [self.king]
        while stack:
            x = stack.pop()
            if x not in self.dead:
                out.append(x)
            stack.extend(reversed(self.children[x]))
        return out
```

## Interview choice
Approach 1 [Likely]; name the pre-order equivalence first.
