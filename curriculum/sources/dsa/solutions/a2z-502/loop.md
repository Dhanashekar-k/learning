# Topological sort or Kahn's algorithm: model 7-step loop

[Topological sort (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/topological-sort/1) · Day 24, optional · Tools allowed: Days 1 to 24 (adjacency lists, cycle detection and topological order, Day 24)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: V vertices, directed edges [u, v] of a DAG; return any topological order; signature `topoSort(self, V, edges)` [Unclear]. The checker accepts any valid order.

## 1. Constraints
- 1 ≤ V ≤ 10^5, edges up to 2 · 10^5 [Unclear].
- Kahn and DFS are both O(V + E) [Certain].

**Common wrong turn here:** sorting vertices by in-degree once (in-degrees change as vertices are removed).

## 2. Contract
- **Input:** V, `edges`.
- **Output:** a permutation of 0..V − 1 with u before v for every edge [Certain].
- **Edge cases the output must handle:**
  - no edges (any order);
  - a single chain;
  - several sources.

**Common wrong turn here:** returning only the vertices that appear in edges.

## 3. Brute force
Repeatedly pick a remaining vertex with no edge from another remaining vertex, scanning all edges each time. Time O(V² · E) as written, space O(V) [Certain].

**Common wrong turn here:** picking a vertex with no outgoing edges first (that builds the reverse order).

## 4. Target complexity
O(V + E) [Certain].

**Common wrong turn here:** nothing faster: every edge is read.

## 5. Redundancy
> Each pick rescans every edge, though keeping each vertex's count of incoming edges from remaining vertices and decrementing it on removal finds new sources in O(1) per edge.

**Common wrong turn here:** not naming in-degree counts.

## 6. Tool and invariant
> indeg[v] = number of edges into v from vertices not yet output; v is safe to output exactly when indeg[v] = 0.

**Common wrong turn here:** decrementing in-degrees before the vertex is popped.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Compute in-degrees; queue all zero-in-degree vertices.
2. Pop u, output it, decrement its successors, enqueue those reaching 0.
3. Return the output.

| Input | Expected | What it catches |
|---|---|---|
| `V = 4, edges = [[3, 0], [1, 0], [2, 0]]` | `[3, 2, 1, 0]` | several sources (any valid order) |
| `V = 6, edges = [[5, 2], [5, 0], [4, 0], [4, 1], [2, 3], [3, 1]]` | `[5, 4, 2, 3, 1, 0]` | the classic example |
| `V = 1, edges = []` | `[0]` | one vertex |
| `V = 3, edges = []` | `[0, 1, 2]` | no edges |

**Common wrong turn here:** no no-edges test.

## If you got stuck
- **At step 3:** a comprehension gap. Order the second test by hand.
- **At step 5:** the real algorithmic difficulty. Which vertices can go first?
- **At step 7:** an implementation problem. Track in-degrees from unremoved vertices.
