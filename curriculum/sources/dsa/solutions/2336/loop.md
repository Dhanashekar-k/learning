# 2336. Smallest Number in Infinite Set: model 7-step loop

[LeetCode 2336](https://leetcode.com/problems/smallest-number-in-infinite-set/) · Day 18, optional · Tools allowed: Days 1 to 18 (heaps, Day 18)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ num ≤ 1000; at most 1000 calls [Likely].
- A counter for untouched numbers plus a heap of returned numbers gives O(log n) per call [Certain].

**Common wrong turn here:** pushing every number up front.

## 2. Contract
- **Input:** `SmallestInfiniteSet()`, then `popSmallest()` and `addBack(num)` calls.
- **Output:** popSmallest returns the smallest number still in the set [Certain].
- **Edge cases the output must handle:**
  - addBack of a number still present (no effect);
  - addBack below the counter;
  - addBack of a number never removed.

**Common wrong turn here:** allowing duplicates in the heap.

## 3. Brute force
A boolean array of removed numbers; popSmallest scans from 1. Time O(n) per pop, space O(n) [Certain].

**Common wrong turn here:** no upper bound on the scan (numbers can be as large as the number of pops).

## 4. Target complexity
O(log n) per call [Certain].

**Common wrong turn here:** a balanced tree (same bound, heavier).

## 5. Redundancy
> Scanning from 1 re-checks removed numbers each time, though every number at or above the counter is still present, so only re-added numbers below the counter need a heap.

**Common wrong turn here:** not separating the counter from the heap.

## 6. Tool and invariant
> The set equals {heap contents} ∪ {next, next + 1, …}; the heap holds only values below next, each once (a set guards duplicates).

**Common wrong turn here:** pushing a value ≥ next into the heap.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. next = 1, heap = [], inheap = set().
2. popSmallest: heap top if present, else next and next += 1.
3. addBack(num): if num < next and not in the heap, push it.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["SmallestInfiniteSet", "addBack", "popSmallest", "popSmallest", "popSmallest", "addBack", "popSmallest", "popSmallest", "popSmallest"], args = [[], [2], [], [], [], [1], [], [], []]` | `[None, None, 1, 2, 3, None, 1, 4, 5]` | the ordinary case |
| `ops = ["SmallestInfiniteSet", "popSmallest", "addBack", "addBack", "popSmallest", "popSmallest"], args = [[], [], [1], [1], [], []]` | `[None, 1, None, None, 1, 2]` | duplicate addBack |
| `ops = ["SmallestInfiniteSet", "addBack", "popSmallest"], args = [[], [5], []]` | `[None, None, 1]` | addBack of a present number |
| `ops = ["SmallestInfiniteSet", "popSmallest", "popSmallest", "addBack", "popSmallest"], args = [[], [], [], [2], []]` | `[None, 1, 2, None, 2]` | re-add below the counter |

**Common wrong turn here:** no duplicate-addBack test.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the first test.
- **At step 5:** the real algorithmic difficulty. Which numbers can you describe without storing them?
- **At step 7:** an implementation problem. Guard duplicates in the heap.
