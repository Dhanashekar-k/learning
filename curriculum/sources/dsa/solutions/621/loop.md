# 621. Task Scheduler: model 7-step loop

[LeetCode 621](https://leetcode.com/problems/task-scheduler/) · Day 18, core · Tools allowed: Days 1 to 18 (heaps, Day 18; greedy counting).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^4 tasks, letters A to Z; cooldown n from 0 to 100 [Likely].
- Exhaustive search over schedules is exponential; with at most 26 task types, simulating with a heap is O(T log 26) and a counting formula is O(T) [Certain].

**Common wrong turn here:** simulating time unit by unit with a scan over all task types and calling it optimal without an argument.

## 2. Contract
- **Input:** `tasks` (letters) and n.
- **Output:** the minimum number of time units to finish all tasks, where each unit runs one task or idles, and two runs of the same letter must be at least n units apart (n idle-or-other slots between them) [Certain].
- **Edge cases the output must handle:**
  - n = 0 (answer = number of tasks);
  - one task type;
  - many types, so no idling is needed;
  - several types tied for the highest count.

**Common wrong turn here:** forgetting that the answer can never be less than the number of tasks.

## 3. Brute force
Shortest-path search over states (remaining count and cooldown of each type), one time unit per step. Exponential in general, space likewise [Certain].

**Common wrong turn here:** a greedy simulation that always runs the alphabetically first available task.

## 4. Target complexity
O(T) (or O(T log 26) by simulation) [Certain].

**Common wrong turn here:** sorting the tasks themselves, which ignores that only the counts matter.

## 5. Redundancy
> The search explores every order, though only the counts matter, and the most frequent task forces `(maxCount − 1)` gaps of length n, which other tasks can only fill.

**Common wrong turn here:** "orders are many" without naming what the most frequent task forces.

## 6. Tool and invariant
> Lay out the most frequent task(s) as `maxCount` columns separated by n slots: the lower bound `(maxCount − 1)·(n + 1) + numMax` (numMax = how many types share the top count) is achievable by filling slots round-robin, and if the slots overflow no idling is needed, so the answer is `max(len(tasks), that bound)`.

**Common wrong turn here:** forgetting `numMax`, the tied types that occupy the last row.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Count each letter; `m` = the largest count; `numMax` = how many letters have count m.
2. `bound = (m − 1)·(n + 1) + numMax`.
3. Return `max(len(tasks), bound)`.

| Input | Expected | What it catches |
|---|---|---|
| `tasks = ["A", "A", "A", "B", "B", "B"], n = 2` | `8` | ties for the top count |
| `tasks = ["A", "A", "A", "B", "B", "B"], n = 0` | `6` | no cooldown |
| `tasks = ["A", "A", "A", "A", "A", "A", "B", "C", "D", "E", "F", "G"], n = 2` | `16` | one dominant task |
| `tasks = ["A"], n = 5` | `1` | a single task |
| `tasks = ["A", "B", "C", "D"], n = 3` | `4` | no idling needed |
| `tasks = ["A", "A", "B", "B"], n = 3` | `6` | idle slots in the middle |

**Common wrong turn here:** no test where the task count exceeds the bound.

## If you got stuck
- **At step 3:** a comprehension gap. Write a schedule for the first test with `_` for idle.
- **At step 5:** the real algorithmic difficulty. The most frequent task dictates the skeleton; everything else fills it or overflows it.
- **At step 7:** an implementation problem. Include `numMax` and take the max with the task count.
