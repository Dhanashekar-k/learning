# Kosaraju's algorithm: model 7-step loop

[Kosaraju's algorithm (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/kosaraju's-algorithm?category=additional-algorithms&source=strivers-a2z-dsa-sheet) · Day 40, optional · Tools allowed: Days 1 to 40 (spanning trees, bridges and ordering, Day 40)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: V vertices and directed edges; return the number of strongly connected components; signature `kosaraju(self, V, edges)` [Unclear].

## 1. Constraints
- 1 ≤ V ≤ 10^5, E ≤ 2 · 10^5 [Unclear].
- Kosaraju and Tarjan are O(V + E) [Certain].

**Common wrong turn here:** counting weakly connected components (ignoring direction).

## 2. Contract
- **Input:** V, `edges`.
- **Output:** the number of SCCs [Certain].
- **Edge cases the output must handle:**
  - a DAG (V components);
  - one big cycle (1);
  - self-loops.

**Common wrong turn here:** running the second pass on the original graph.

## 3. Brute force
Compute every vertex's reachable set; u and v share a component iff each reaches the other. Time O(V · (V + E)), space O(V²) [Certain].

**Common wrong turn here:** testing reachability in one direction only.

## 4. Target complexity
O(V + E) [Certain].

**Common wrong turn here:** nothing faster: every edge is read.

## 5. Redundancy
> Per-vertex searches recompute reachability, though finishing times from one DFS order the components so that, on the reversed graph, each search started in decreasing finish order stays inside exactly one SCC.

**Common wrong turn here:** not naming finish order and the reversed graph.

## 6. Tool and invariant
> The vertex with the latest finish time lies in a source component of the condensation; in the reversed graph that component is a sink, so a search from it covers exactly that component.

**Common wrong turn here:** processing in increasing finish order.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Iterative DFS on the graph, record finish order.
2. Reverse edges; search from vertices in decreasing finish order, counting new searches.
3. Return the count.

| Input | Expected | What it catches |
|---|---|---|
| `V = 5, edges = [[1, 0], [0, 2], [2, 1], [0, 3], [3, 4]]` | `3` | the ordinary case |
| `V = 3, edges = [[0, 1], [1, 2]]` | `3` | a DAG |
| `V = 1, edges = []` | `1` | one vertex |
| `V = 3, edges = [[0, 1], [1, 2], [2, 0]]` | `1` | one cycle |

**Common wrong turn here:** no DAG test.

## If you got stuck
- **At step 3:** a comprehension gap. Find the components of the first test by hand.
- **At step 5:** the real algorithmic difficulty. Which component finishes last in a DFS?
- **At step 7:** an implementation problem. Search the reversed graph in reverse finish order.
