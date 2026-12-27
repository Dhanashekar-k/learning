# Rat in a Maze: model 7-step loop

[Rat in a Maze Problem (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/rat-in-a-maze-problem/1) · Day 20, optional · Tools allowed: Days 1 to 20 (backtracking with constraints and pruning, Day 20)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: an n × n grid of 0/1 where 1 is open; the rat starts at (0, 0) and must reach (n − 1, n − 1) moving U, D, L, R without revisiting a cell; return all paths as strings in lexicographic order, or [] if none; signature `findPath(self, mat)` [Unclear].

## 1. Constraints
- 2 ≤ n ≤ 5 [Unclear].
- Paths can be exponential in number; backtracking explores each simple path once [Certain].

**Common wrong turn here:** BFS, which finds shortest paths but not all paths.

## 2. Contract
- **Input:** `mat`.
- **Output:** every simple path from the top-left to the bottom-right as a move string, sorted [Certain].
- **Edge cases the output must handle:**
  - start blocked ([]);
  - end blocked ([]);
  - several paths.

**Common wrong turn here:** allowing revisits.

## 3. Brute force
Blindest version: every move string up to length n² − 1 over {D, L, R, U}, O(4^(n²)) [Certain]. A usable brute force grows all partial simple paths breadth-first, each carrying its own copy of the visited cells, and sorts the finished ones at the end. Time and space O(P · n²) for P partial paths, all of one length held at once [Certain].

**Common wrong turn here:** sharing one visited set across queue entries, which lets one path block another.

## 4. Target complexity
O(number of simple paths · n²) by backtracking [Certain].

**Common wrong turn here:** nothing much better: the output can be exponential.

## 5. Redundancy
> Enumerating move strings blindly tries walls and revisits, though walking the grid with a visited mark only extends paths that are still valid.

**Common wrong turn here:** not naming the visited mark.

## 6. Tool and invariant
> go(r, c, path) stands on an open unvisited cell; at the target record path; otherwise try D, L, R, U (lexicographic) into open unvisited cells, unmarking on return.

**Common wrong turn here:** forgetting to unmark, which blocks other paths.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Return [] if the start or end is blocked.
2. DFS in D, L, R, U order with a visited grid.
3. Paths come out sorted.

| Input | Expected | What it catches |
|---|---|---|
| `mat = [[1, 0, 0, 0], [1, 1, 0, 1], [1, 1, 0, 0], [0, 1, 1, 1]]` | `["DDRDRR", "DRDDRR"]` | the ordinary case |
| `mat = [[1, 0], [1, 0]]` | `[]` | end blocked |
| `mat = [[1, 1], [1, 1]]` | `["DR", "RD"]` | two paths |
| `mat = [[0, 1], [1, 1]]` | `[]` | start blocked |

**Common wrong turn here:** no start-blocked test.

## If you got stuck
- **At step 3:** a comprehension gap. Trace both paths of the first test.
- **At step 5:** the real algorithmic difficulty. What stops a path from looping?
- **At step 7:** an implementation problem. Unmark cells when backtracking.
