# 841. Keys and Rooms: model 7-step loop

[LeetCode 841](https://leetcode.com/problems/keys-and-rooms/) · Day 1 cold set (baseline, unlabelled) · Best tool: graph traversal (DFS or BFS) from node 0 with a visited set; traversal is taught on Days 22 and 23, adjacency lists on Day 24.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n rooms, 2 ≤ n ≤ 1000; at most 3000 keys in total; every key is a valid room number [Likely].
- With n + keys ≤ 4000, even a quadratic approach runs, so the constraint is not the obstacle; recognising the graph is [Certain].

**Common wrong turn here:** assuming keys are found in room order, so that rooms must be opened 0, 1, 2, ...

## 2. Contract
- **Input:** `rooms`, where `rooms[i]` lists the keys found in room `i`; room 0 starts unlocked.
- **Output:** `True` if every room can eventually be entered, else `False` [Certain].
- **Edge cases the output must handle:**
  - room 0 holds no keys (and n ≥ 2): `False`;
  - keys to rooms already open, including a key to the room itself;
  - cycles (room 1 holds the key to room 0);
  - a room reachable only through a long chain.

**Common wrong turn here:** treating it as "is every room's key somewhere in the input", which ignores that a key locked inside an unreachable room is useless.

## 3. Brute force
Keep a set of open rooms; repeat full passes, adding every key found in any open room, until a pass adds nothing. Up to n passes of O(n + k): time O(n·(n + k)), space O(n) [Certain].

**Common wrong turn here:** stopping after one pass, which misses rooms opened late in the pass whose keys open earlier-indexed rooms.

## 4. Target complexity
O(n + k), with k the total number of keys: read each room's keys once [Certain].

**Common wrong turn here:** worrying about shortest paths; only reachability is asked, so any traversal order works.

## 5. Redundancy
> The brute force rereads the keys of rooms it has already processed on every pass, though a room's keys never change once read.

**Common wrong turn here:** describing the waste as "passes that add nothing"; the cost is in the rooms re-read during the passes that do add something.

## 6. Tool and invariant
> Rooms are nodes and keys are directed edges, so this is reachability from node 0: a traversal marks a room visited when it is first reached and reads its keys exactly once, and at the end the visited set is exactly the set of reachable rooms.

**Common wrong turn here:** marking a room visited when it is popped instead of when it is pushed, which can push the same room many times (still correct, but more work).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `seen = {0}`, `stack = [0]`.
2. While the stack is not empty: pop a room; for each key in it, if the key is not in `seen`, add it to `seen` and push it.
3. Return `len(seen) == n`.

| Input | Expected | What it catches |
|---|---|---|
| `rooms = [[1], [2], [3], []]` | `True` | a simple chain |
| `rooms = [[1, 3], [3, 0, 1], [2], [0]]` | `False` | room 2's key is only inside room 2 |
| `rooms = [[], [0]]` | `False` | room 0 has no keys |
| `rooms = [[1], [0]]` | `True` | a cycle back to the start |
| `rooms = [[2], [], [1]]` | `True` | keys are not found in room order |
| `rooms = [[0], [1]]` | `False` | keys to rooms already open, including itself |

**Common wrong turn here:** comparing the number of distinct keys with n - 1 instead of traversing.

## If you got stuck
- **At step 3:** a comprehension gap. Act it out on the second example: open room 0, collect keys, open what you can, and notice where you get stuck.
- **At step 5:** the real algorithmic difficulty. Once you see "from what I have, what can I reach", it is a graph; the rest is a standard traversal.
- **At step 7:** an implementation problem. Mark rooms when you push them and start the visited set with room 0 already in it.
