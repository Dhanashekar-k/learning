# 841. Keys and Rooms: solutions

[LeetCode 841](https://leetcode.com/problems/keys-and-rooms/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Repeated passes: every open room contributes its keys; stop when a pass opens nothing new.

**Complexity.** Time O(n·(n + k)) for n rooms and k keys; space O(n) [Certain].

```python
class Solution:
    def canVisitAllRooms(self, rooms: List[List[int]]) -> bool:
        open_ = {0}
        changed = True
        while changed:
            changed = False
            for r in list(open_):
                for key in rooms[r]:
                    if key not in open_:
                        open_.add(key)
                        changed = True
        return len(open_) == len(rooms)
```

## Approach 1: Depth-first search with an explicit stack
**Idea.** Rooms are nodes, keys are directed edges. Traverse from room 0, marking rooms when they are first pushed. Graph traversal is taught on Days 22 to 24.

**Why it works.** Invariant: every room in `seen` is reachable from room 0 (it was reached through a key from a reachable room), and every reachable room is eventually added (each popped room's keys are all examined). Each room is pushed once, so each key list is read once [Certain].

**Complexity.** Time O(n + k), space O(n) [Certain].

```python
class Solution:
    def canVisitAllRooms(self, rooms: List[List[int]]) -> bool:
        seen = {0}
        stack = [0]
        while stack:
            r = stack.pop()
            for key in rooms[r]:
                if key not in seen:
                    seen.add(key)
                    stack.append(key)
        return len(seen) == len(rooms)
```

## Approach 2: Breadth-first search with a queue
**Idea.** The same traversal in first-in, first-out order. The order of visiting does not matter for reachability; BFS is taught on Day 23.

**Why it works.** Same invariant as Approach 1; only the order in which reachable rooms are expanded changes [Certain].

**Complexity.** Time O(n + k), space O(n) [Certain].

```python
from collections import deque

class Solution:
    def canVisitAllRooms(self, rooms: List[List[int]]) -> bool:
        seen = [False] * len(rooms)
        seen[0] = True
        q = deque([0])
        count = 1
        while q:
            r = q.popleft()
            for key in rooms[r]:
                if not seen[key]:
                    seen[key] = True
                    count += 1
                    q.append(key)
        return count == len(rooms)
```

## Interview choice
Approach 1 [Likely]: say "this is reachability from node 0 in a directed graph", then write the iterative DFS. The interviewer cares that you recognise the graph and mark nodes on push; BFS is equally fine. A recursive DFS can reach depth 1000 on a chain of rooms, which is Python's default recursion limit [Certain]; whether LeetCode raises that limit is [Unclear], so prefer the iterative form.
