# 1834. Single-Threaded CPU: model 7-step loop

[LeetCode 1834](https://leetcode.com/problems/single-threaded-cpu/) · Day 38 · Tools allowed: Days 1 to 38 (events in time order with a heap, Days 18 and 38).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; enqueue and processing times from 1 to 10^9 [Likely].
- Scanning all waiting tasks at each step is O(n^2) = 10^10: too slow. Sorting plus a heap is O(n log n) [Certain].

**Common wrong turn here:** advancing time one unit at a time (times reach 10^9).

## 2. Contract
- **Input:** `tasks[i] = [enqueueTime, processingTime]`.
- **Output:** the order in which the CPU processes task indices: whenever idle, it takes the available task with the shortest processing time, ties by smaller index, and if none is available it waits for the next enqueue [Certain].
- **Edge cases the output must handle:**
  - an idle gap before the next task arrives;
  - several tasks arriving at once;
  - ties in processing time.

**Common wrong turn here:** forgetting to jump the clock forward when the queue is empty.

## 3. Brute force
Simulate: at each step collect all unprocessed tasks with enqueue ≤ time, pick the best by (processing, index), advance time; if none, jump to the earliest enqueue. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** breaking ties by enqueue time instead of index.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** re-sorting the waiting tasks after every step.

## 5. Redundancy
> Rescanning every waiting task at each step repeats comparisons, though tasks only ever join the waiting set in enqueue order, so sorting by enqueue time once and keeping the waiting set in a min-heap keyed by (processing time, index) gives the next task in O(log n).

**Common wrong turn here:** "rescans repeat" without separating arrival order from service order.

## 6. Tool and invariant
> Sort indices by enqueue time; before each pick, push every task with enqueue ≤ time into the heap; if the heap is empty, set time to the next enqueue time; pop (processing, index) and add its processing time to the clock.

**Common wrong turn here:** pushing only one arriving task per step.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `order = sorted(range(n), key=enqueue)`, pointer p, `time = 0`, heap.
2. While output is not full: if the heap is empty, jump time; push all arrivals; pop and record.
3. Return the order.

| Input | Expected | What it catches |
|---|---|---|
| `tasks = [[1, 2], [2, 4], [3, 2], [4, 1]]` | `[0, 2, 3, 1]` | the ordinary case |
| `tasks = [[7, 10], [7, 12], [7, 5], [7, 4], [7, 2]]` | `[4, 3, 2, 0, 1]` | simultaneous arrivals |
| `tasks = [[1, 1]]` | `[0]` | one task |
| `tasks = [[5, 2], [1, 3]]` | `[1, 0]` | idle gap |
| `tasks = [[1, 2], [1, 2]]` | `[0, 1]` | tie by index |

**Common wrong turn here:** no idle-gap test.

## If you got stuck
- **At step 3:** a comprehension gap. Simulate the first test on a timeline.
- **At step 5:** the real algorithmic difficulty here is small: arrival order and service order need two structures.
- **At step 7:** an implementation problem. Jump the clock when the heap is empty, then push all arrivals.
