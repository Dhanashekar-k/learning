# Disjoint Set: model 7-step loop

[Disjoint Set (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/disjoint-set-union-find/1) · Day 25, optional · Tools allowed: Days 1 to 25 (union-find and Dijkstra, Day 25)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Interface chosen here: class `DisjointSet(n)` with `union(u, v)` (True if it merged two sets), `connected(u, v)` and `size(u)` (size of u's set), all implementation-independent so different representatives give the same answers [Unclear].

## 1. Constraints
- n up to 10^5, operations up to 2 · 10^5 [Unclear].
- Union by size with path compression gives O(α(n)) amortised per operation [Certain].

**Common wrong turn here:** relabelling every member on each union (O(n) per union).

## 2. Contract
- **Input:** operations on n elements.
- **Output:** the results of union, connected and size [Certain].
- **Edge cases the output must handle:**
  - union of two elements already together (False);
  - size of a singleton (1);
  - connected(u, u) (True).

**Common wrong turn here:** returning a representative, which differs between implementations.

## 3. Brute force
A label per element; union relabels every element of one set. Time O(n) per union, O(1) connected, O(n) size, space O(n) [Certain].

**Common wrong turn here:** relabelling only the two named elements.

## 4. Target complexity
O(α(n)) amortised [Certain].

**Common wrong turn here:** O(log n) with union by size alone (also acceptable).

## 5. Redundancy
> Relabelling touches every member of a set on each union, though a forest of parent pointers merges two sets by changing one pointer, and path compression keeps the trees nearly flat.

**Common wrong turn here:** not naming parent pointers.

## 6. Tool and invariant
> Each set is one tree; its root is the representative and size[root] its element count; attaching the smaller root under the larger keeps depth O(log n), and compression only shortens paths.

**Common wrong turn here:** updating size at a non-root.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. parent[i] = i, size[i] = 1.
2. find with path compression; union attaches the smaller root to the larger.
3. connected compares roots; size reads size[root].

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["DisjointSet", "union", "union", "connected", "connected", "size"], args = [[5], [0, 1], [1, 2], [0, 2], [0, 3], [1]]` | `[None, True, True, True, False, 3]` | the ordinary case |
| `ops = ["DisjointSet", "union", "union"], args = [[3], [0, 1], [1, 0]]` | `[None, True, False]` | repeated union |
| `ops = ["DisjointSet", "size", "connected"], args = [[2], [1], [1, 1]]` | `[None, 1, True]` | singleton |
| `ops = ["DisjointSet", "union", "union", "union", "size", "connected"], args = [[6], [0, 1], [2, 3], [1, 3], [2], [0, 2]]` | `[None, True, True, True, 4, True]` | merging two pairs |

**Common wrong turn here:** no repeated-union test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the trees after each union in the last test.
- **At step 5:** the real algorithmic difficulty. How can one pointer change merge two sets?
- **At step 7:** an implementation problem. Update size only at roots.
