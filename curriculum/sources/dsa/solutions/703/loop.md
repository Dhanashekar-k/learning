# 703. Kth Largest Element in a Stream: model 7-step loop

[LeetCode 703](https://leetcode.com/problems/kth-largest-element-in-a-stream/) · Day 18, core · Tools allowed: Days 1 to 18 (heaps, Day 18).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- k up to 10^4; up to 10^4 initial numbers and up to 10^4 calls to `add`; values within ±10^4; whenever `add` returns, at least k numbers have been seen [Likely].
- Sorting on every `add` is O(n log n) per call, about 10^4 · 2·10^4 · 15 ≈ 3·10^9 in total: too slow. O(log k) per call is the target [Certain].

**Common wrong turn here:** keeping all numbers in a max-heap and popping k times per query.

## 2. Contract
- **Input:** a constructor `KthLargest(k, nums)` and calls `add(val)`.
- **Output:** each `add` inserts `val` and returns the k-th largest value seen so far (duplicates count separately) [Certain].
- **Edge cases the output must handle:**
  - starting with k − 1 numbers (including none when k = 1);
  - duplicates;
  - negative values;
  - a new value smaller than the current answer.

**Common wrong turn here:** treating duplicates as one value.

## 3. Brute force
Keep every number in a list; on `add`, append and sort, return `sorted_list[-k]`. Time O(n log n) per `add`, space O(n) [Certain].

**Common wrong turn here:** forgetting to include the initial numbers.

## 4. Target complexity
O(log k) per `add`, O(k) space [Certain].

**Common wrong turn here:** a sorted list with insertion, which is O(n) per `add` (fast in practice, but not the target).

## 5. Redundancy
> The brute force keeps and re-sorts every number, though only the k largest can ever be the answer, and among them only the smallest is reported.

**Common wrong turn here:** "sorting repeats" without saying which numbers can be thrown away.

## 6. Tool and invariant
> A min-heap holding exactly the k largest values seen so far (fewer only before k values have arrived): push the new value, pop if the size exceeds k, and the top is the k-th largest.

**Common wrong turn here:** a max-heap, whose top is the largest, not the k-th largest.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Constructor: heapify `nums`, pop until the size is at most k.
2. `add`: push `val`; if the size exceeds k, pop.
3. Return the heap's top.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["KthLargest", "add", "add", "add", "add", "add"], args = [[3, [4, 5, 8, 2]], [3], [5], [10], [9], [4]]` | `[None, 4, 5, 5, 8, 8]` | the ordinary case |
| `ops = ["KthLargest", "add", "add"], args = [[1, []], [-3], [-2]]` | `[None, -3, -2]` | empty start with k = 1 |
| `ops = ["KthLargest", "add", "add", "add"], args = [[2, [0]], [-1], [1], [-2]]` | `[None, -1, 0, 0]` | k − 1 numbers at the start |
| `ops = ["KthLargest", "add"], args = [[1, [5, 5, 5]], [5]]` | `[None, 5]` | duplicates |
| `ops = ["KthLargest", "add", "add"], args = [[3, [1, 2, 3, 4]], [0], [10]]` | `[None, 2, 3]` | trimming the initial numbers |

**Common wrong turn here:** never testing a start with fewer than k numbers.

## If you got stuck
- **At step 3:** a comprehension gap. Track the sorted list by hand for the first test.
- **At step 5:** the real algorithmic difficulty. Keep only the top k; the k-th largest is the smallest of them, so use a min-heap.
- **At step 7:** an implementation problem. Trim in the constructor too.
