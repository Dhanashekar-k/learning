# M Coloring Problem: model 7-step loop

[M-Coloring Problem (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/m-coloring-problem-1587115620/1) · Day 20, optional · Tools allowed: Days 1 to 20 (backtracking with constraints and pruning, Day 20)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: an undirected graph on n vertices given as an edge list; return True if the vertices can be coloured with at most m colours so that adjacent vertices differ; signature `graphColoring(self, n, edges, m)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 20; 1 ≤ m ≤ n [Unclear].
- Brute force is m^n; backtracking with conflict checks prunes most of it [Certain].

**Common wrong turn here:** greedy colouring, which can fail where a valid colouring exists.

## 2. Contract
- **Input:** n, `edges`, m.
- **Output:** `True` if a proper colouring with ≤ m colours exists [Certain].
- **Edge cases the output must handle:**
  - no edges (True for m ≥ 1);
  - a triangle with m = 2 (False);
  - self-loops (never colourable).

**Common wrong turn here:** treating the graph as directed.

## 3. Brute force
Try all m^n colour assignments. Time O(m^n · E), space O(n) [Certain].

**Common wrong turn here:** checking only some edges.

## 4. Target complexity
Exponential in the worst case (it is NP-complete), but backtracking with early conflict checks [Certain].

**Common wrong turn here:** expecting a polynomial algorithm.

## 5. Redundancy
> Trying full assignments checks conflicts only at the end, though checking each vertex against its already-coloured neighbours as it is coloured abandons a bad prefix immediately.

**Common wrong turn here:** not naming the early check.

## 6. Tool and invariant
> go(v) colours vertices v.. given a valid colouring of 0..v − 1; colour c is allowed for v when no coloured neighbour has c.

**Common wrong turn here:** checking all neighbours, including uncoloured ones with colour 0.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Adjacency lists; colour = [−1] · n.
2. go(v): for c in range(m) allowed → assign, recurse, unassign.
3. Return go(0).

| Input | Expected | What it catches |
|---|---|---|
| `n = 4, edges = [[0, 1], [1, 2], [2, 3], [3, 0], [0, 2]], m = 3` | `True` | the ordinary case |
| `n = 3, edges = [[0, 1], [1, 2], [0, 2]], m = 2` | `False` | triangle with two colours |
| `n = 3, edges = [], m = 1` | `True` | no edges |
| `n = 2, edges = [[0, 1]], m = 1` | `False` | one colour, one edge |

**Common wrong turn here:** no triangle test.

## If you got stuck
- **At step 3:** a comprehension gap. Colour the first graph by hand.
- **At step 5:** the real algorithmic difficulty. When can you abandon a partial colouring?
- **At step 7:** an implementation problem. Check only coloured neighbours.
