# 752. Open the Lock: model 7-step loop

[LeetCode 752](https://leetcode.com/problems/open-the-lock/) · Day 23, core · Tools allowed: Days 1 to 23 (BFS over an implicit state graph, Day 23).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 500 dead ends; codes are 4 digits; the lock starts at `"0000"` [Likely].
- The state space is 10^4 codes with 8 moves each: BFS over all of it is about 8·10^4 steps [Certain].

**Common wrong turn here:** a greedy per-wheel answer (sum of shortest turns per wheel), which ignores dead ends.

## 2. Contract
- **Input:** `deadends` and `target`.
- **Output:** the fewest single-wheel turns (one step up or down, wrapping 9↔0) from `"0000"` to target without ever showing a dead end, or −1 [Certain].
- **Edge cases the output must handle:**
  - `"0000"` itself is a dead end (−1);
  - target surrounded by dead ends (−1);
  - target equals `"0000"` (0).

**Common wrong turn here:** checking whether `"0000"` is dead only after starting the search.

## 3. Brute force
A general shortest-path search (Dijkstra with a heap) over all codes, ignoring that every move costs 1. Time O(V log V) with V = 10^4, space O(V) [Certain].

**Common wrong turn here:** DFS with a depth limit, which is exponential and still needs a visited set.

## 4. Target complexity
O(V · 8) = O(10^4) [Certain].

**Common wrong turn here:** building the whole graph explicitly before searching.

## 5. Redundancy
> The heap orders states by distance, though with unit-cost moves a FIFO queue already produces them in distance order, so the log factor buys nothing.

**Common wrong turn here:** "Dijkstra is slower" without saying why BFS is enough.

## 6. Tool and invariant
> BFS from `"0000"` with dead ends pre-marked as visited; each state's 8 neighbours come from turning one wheel up or down; the first time the target is dequeued, its level is the answer.

**Common wrong turn here:** forgetting the wrap-around between 0 and 9.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `seen = set(deadends)`; if `"0000"` is in it, return −1; add it.
2. BFS by levels; at each code, if it is the target return the level; otherwise queue its unseen neighbours.
3. Return −1.

| Input | Expected | What it catches |
|---|---|---|
| `deadends = ["0201", "0101", "0102", "1212", "2002"], target = "0202"` | `6` | detours around dead ends |
| `deadends = ["8888"], target = "0009"` | `1` | wrap-around |
| `deadends = ["8887", "8889", "8878", "8898", "8788", "8988", "7888", "9888"], target = "8888"` | `-1` | target fenced off |
| `deadends = ["0000"], target = "8888"` | `-1` | the start is dead |
| `deadends = ["1111"], target = "0000"` | `0` | already open |

**Common wrong turn here:** no test where the start is a dead end.

## If you got stuck
- **At step 3:** a comprehension gap. Write the 8 neighbours of `"0000"`.
- **At step 5:** the real algorithmic difficulty. See the codes as graph nodes; equal move costs mean BFS.
- **At step 7:** an implementation problem. Pre-mark dead ends, handle the start, wrap with `(d ± 1) % 10`.
