# 1971. Find if Path Exists in Graph: model 7-step loop

[LeetCode 1971](https://leetcode.com/problems/find-if-path-exists-in-graph/) · Day 25, core · Tools allowed: Days 1 to 25 (graph traversal, Days 22 to 24; union-find, Day 25).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 2·10^5 vertices and 2·10^5 undirected edges, no duplicates or self-loops [Likely].
- Edge-scanning until nothing changes is O(V·E): far too slow. BFS, DFS or union-find is O(V + E) [Certain].

**Common wrong turn here:** recursive DFS over up to 2·10^5 vertices.

## 2. Contract
- **Input:** n, `edges`, `source`, `destination`.
- **Output:** `True` if a path connects source and destination [Certain].
- **Edge cases the output must handle:**
  - source equals destination (True, even with no edges);
  - no edges;
  - source and destination in different components.

**Common wrong turn here:** returning False when source equals destination.

## 3. Brute force
Start with `{source}` and repeatedly scan every edge, adding the other end of any edge with one end reached, until a scan adds nothing. Time O(V·E), space O(V) [Certain].

**Common wrong turn here:** treating edges as directed.

## 4. Target complexity
O(V + E) [Certain].

**Common wrong turn here:** computing all-pairs connectivity.

## 5. Redundancy
> The scans re-read edges whose ends are both settled, though each vertex's edges matter only once, right after the vertex is reached, which a traversal with an adjacency list provides.

**Common wrong turn here:** "scans repeat" without adjacency lists.

## 6. Tool and invariant
> BFS from source over an adjacency list, marking vertices when queued; destination is reachable exactly when it gets marked.

**Common wrong turn here:** marking on dequeue, which queues vertices several times.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If source equals destination, return True.
2. Build adjacency lists; BFS from source with a visited array.
3. Return True when destination is reached, False when the queue empties.

| Input | Expected | What it catches |
|---|---|---|
| `n = 3, edges = [[0, 1], [1, 2], [2, 0]], source = 0, destination = 2` | `True` | the ordinary case |
| `n = 6, edges = [[0, 1], [0, 2], [3, 5], [5, 4], [4, 3]], source = 0, destination = 5` | `False` | different components |
| `n = 1, edges = [], source = 0, destination = 0` | `True` | source equals destination |
| `n = 2, edges = [], source = 0, destination = 1` | `False` | no edges |
| `n = 4, edges = [[0, 1], [2, 3]], source = 1, destination = 0` | `True` | undirected edge used backwards |

**Common wrong turn here:** no source-equals-destination test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the second test's two components.
- **At step 5:** the real algorithmic difficulty here is small: adjacency lists plus BFS.
- **At step 7:** an implementation problem. Add both directions of every edge.
