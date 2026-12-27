# 1882. Process Tasks Using Servers: model 7-step loop

[LeetCode 1882](https://leetcode.com/problems/process-tasks-using-servers/) · Test 6, cold · Best tool: two heaps in an event simulation (Day 38).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 2·10^5 servers and 2·10^5 tasks; weights and durations up to 2·10^5 [Likely].
- Scanning servers per task is O(n·m) = 4·10^10: too slow. Two heaps give O((n + m) log n) [Certain].

**Common wrong turn here:** advancing time one second at a time while tasks wait (durations are large).

## 2. Contract
- **Input:** `servers` (weights), `tasks` (durations); task j arrives at second j.
- **Output:** `ans[j]` = the server that runs task j, where waiting tasks are assigned in index order to the free server with the smallest (weight, index), and if none is free they wait for the earliest server to finish [Certain].
- **Edge cases the output must handle:**
  - several servers finishing at the same time;
  - tasks piling up while all servers are busy;
  - one server.

**Common wrong turn here:** releasing only one server when several finish at the same time.

## 3. Brute force
Process tasks in order with a clock t = max(t, j); if no server is free at t, jump t to the earliest finish; choose the free server with the smallest (weight, index) by scanning. Time O(n·m), space O(n) [Certain].

**Common wrong turn here:** letting the clock go backwards to j after a long wait.

## 4. Target complexity
O((n + m) log n) [Certain].

**Common wrong turn here:** a single heap ordered by finish time, which ignores weights among free servers.

## 5. Redundancy
> Scanning servers repeats comparisons, though free servers are chosen by (weight, index) and busy servers leave in order of (finish time, weight, index), so a heap for each answers every step in O(log n).

**Common wrong turn here:** "scans repeat" without separating free and busy servers.

## 6. Tool and invariant
> For task j at time t = max(t, j): move every busy server with finish ≤ t into the free heap; if the free heap is empty, set t to the earliest finish and move all servers finishing then; pop the best free server and push it to busy with finish t + tasks[j].

**Common wrong turn here:** forgetting to move all servers that finish at the new t.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `free = [(w, i)]` heapified; `busy = []`; `t = 0`.
2. For each task j apply the rule above.
3. Return the assignments.

| Input | Expected | What it catches |
|---|---|---|
| `servers = [3, 3, 2], tasks = [1, 2, 3, 2, 1, 2]` | `[2, 2, 0, 2, 1, 2]` | the ordinary case |
| `servers = [5, 1, 4, 3, 2], tasks = [2, 1, 2, 4, 5, 2, 1]` | `[1, 4, 1, 4, 1, 3, 2]` | more servers |
| `servers = [1], tasks = [1, 1, 1]` | `[0, 0, 0]` | one server |
| `servers = [2, 1], tasks = [3]` | `[1]` | lighter server first |
| `servers = [1, 1], tasks = [2, 2, 2]` | `[0, 1, 0]` | ties by index, reuse |

**Common wrong turn here:** no test where every server is busy.

## If you got stuck
- **At step 3:** a comprehension gap. Simulate the first test second by second.
- **At step 5:** the real algorithmic difficulty here is small: two heaps, one per state.
- **At step 7:** an implementation problem. Jump the clock and release every server finishing by then.
