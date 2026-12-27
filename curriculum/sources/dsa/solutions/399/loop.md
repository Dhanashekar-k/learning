# 399. Evaluate Division: model 7-step loop

[LeetCode 399](https://leetcode.com/problems/evaluate-division/) · Day 46 (repair) · Tools allowed: Days 1 to 46 (graph BFS/DFS, Days 22 and 23; weighted union-find, Day 25).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 20 equations and 20 queries; variable names 1 to 5 characters; values are positive and the equations are consistent [Likely].
- A search per query over at most 40 variables is tiny [Certain].

**Common wrong turn here:** returning 1.0 for x / x when x never appears in any equation.

## 2. Contract
- **Input:** `equations[i] = [a, b]` with `values[i] = a / b`, and `queries[j] = [c, d]`.
- **Output:** c / d for each query, or −1.0 if it cannot be determined [Certain].
- **Edge cases the output must handle:**
  - unknown variables (−1.0, even for x / x);
  - known x / x (1.0);
  - variables in different components (−1.0).

**Common wrong turn here:** forgetting reverse edges (b / a = 1 / value).

## 3. Brute force
For each query, DFS over the graph with edge weights a→b = v and b→a = 1/v, multiplying along the path. Time O(q · (V + E)), space O(V + E) [Certain].

**Common wrong turn here:** adding along the path instead of multiplying.

## 4. Target complexity
O((E + q) · α) with weighted union-find, or the DFS above (sizes are tiny) [Certain].

**Common wrong turn here:** Floyd-Warshall without need (fine at this size, but O(V^3)).

## 5. Redundancy
> Each query searches the graph again, though every variable in a component can be stored as a ratio to one representative, so c / d is weight(c) / weight(d) when they share a representative.

**Common wrong turn here:** "searches repeat" without ratios to a representative.

## 6. Tool and invariant
> Weighted union-find: `w[x] = x / root(x)`; union a, b with a / b = v sets the root of a under the root of b with the weight that keeps both invariants; query c / d = w[c] / w[d] if roots match.

**Common wrong turn here:** the wrong union weight: it must be `v · w[b] / w[a]` for root(a) → root(b).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. find with path compression multiplying weights.
2. union for each equation.
3. Answer each query, −1.0 for unknown or disconnected.

| Input | Expected | What it catches |
|---|---|---|
| `equations = [["a", "b"], ["b", "c"]], values = [2.0, 3.0], queries = [["a", "c"], ["b", "a"], ["a", "e"], ["a", "a"], ["x", "x"]]` | `[6.0, 0.5, -1.0, 1.0, -1.0]` | the ordinary case |
| `equations = [["a", "b"], ["c", "d"]], values = [1.0, 1.0], queries = [["a", "c"], ["b", "a"]]` | `[-1.0, 1.0]` | separate components |
| `equations = [["x1", "x2"], ["x2", "x3"], ["x3", "x4"]], values = [3.0, 4.0, 5.0], queries = [["x1", "x4"], ["x4", "x1"]]` | `[60.0, 0.016666666666666666]` | a chain both ways |
| `equations = [["a", "b"]], values = [0.5], queries = [["b", "a"], ["a", "b"]]` | `[2.0, 0.5]` | reverse edge |
| `equations = [["a", "b"], ["c", "b"]], values = [2.0, 4.0], queries = [["a", "c"]]` | `[0.5]` | joining through a shared denominator |

**Common wrong turn here:** no x / x test for an unknown x.

## If you got stuck
- **At step 3:** a comprehension gap. Compute a / c in the first test by hand.
- **At step 5:** the real algorithmic difficulty. Store each variable as a ratio to its component's root.
- **At step 7:** an implementation problem. Derive the union weight on paper first.
