# Traversal Techniques: model 7-step loop

[Traversal Techniques (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/traversal-techniques?category=theory-and-traversals&source=strivers-a2z-dsa-sheet) · Day 22, optional · Tools allowed: Days 1 to 22 (grid DFS and BFS, Day 22)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: an undirected graph on vertices 0..V − 1 as adjacency lists; return [BFS order, DFS order], both starting at 0 and visiting neighbours in list order, covering only vertices reachable from 0; signature `bfsAndDfs(self, V, adj)` [Unclear].

## 1. Constraints
- 1 ≤ V ≤ 10^5, edges up to 2 · 10^5 [Unclear].
- Both traversals are O(V + E) [Certain].

**Common wrong turn here:** recursive DFS at 10^5 depth (Python's recursion limit).

## 2. Contract
- **Input:** V, `adj`.
- **Output:** the two visit orders [Certain].
- **Edge cases the output must handle:**
  - V = 1;
  - vertices unreachable from 0 (left out);
  - neighbour lists not in sorted order (follow the list order).

**Common wrong turn here:** sorting neighbours.

## 3. Brute force
The same traversals with slow structures: a list as the queue (`pop(0)` is O(V)) and a list as the visited set (`in` is O(V)). Time O(V · (V + E)), space O(V) [Certain].

**Common wrong turn here:** marking visited when popping in BFS, which lets a vertex enter the queue twice.

## 4. Target complexity
O(V + E) [Certain].

**Common wrong turn here:** nothing faster: every edge must be looked at.

## 5. Redundancy
> The list queue and list visited set make each step scan O(V) elements, though a deque and a boolean array give O(1) per step with the same visit order.

**Common wrong turn here:** saying the algorithm changes (only the structures do).

## 6. Tool and invariant
> BFS: a vertex is marked when enqueued, so it enters the queue once and the queue holds vertices in nondecreasing distance; DFS: the explicit stack holds the current path with each frame's next-neighbour index, reproducing recursive order.

**Common wrong turn here:** pushing all neighbours at once in iterative DFS, which changes the order.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. BFS with deque, mark on enqueue.
2. DFS with a stack of (vertex, next index), mark on push.
3. Return [bfs, dfs].

| Input | Expected | What it catches |
|---|---|---|
| `V = 5, adj = [[1, 2], [0, 3], [0, 4], [1], [2]]` | `[[0, 1, 2, 3, 4], [0, 1, 3, 2, 4]]` | the ordinary case |
| `V = 1, adj = [[]]` | `[[0], [0]]` | one vertex |
| `V = 3, adj = [[1], [0], []]` | `[[0, 1], [0, 1]]` | unreachable vertex |
| `V = 4, adj = [[3, 1], [0, 2], [1, 3], [0, 2]]` | `[[0, 3, 1, 2], [0, 3, 2, 1]]` | list order matters |

**Common wrong turn here:** no unsorted-neighbour test.

## If you got stuck
- **At step 3:** a comprehension gap. Trace both orders for the first test.
- **At step 5:** the real algorithmic difficulty. Which operations scan the whole list?
- **At step 7:** an implementation problem. Keep a next-neighbour index per stack frame.
