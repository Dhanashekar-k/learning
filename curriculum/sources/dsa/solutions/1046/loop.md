# 1046. Last Stone Weight: model 7-step loop

[LeetCode 1046](https://leetcode.com/problems/last-stone-weight/) · Day 18, core · Tools allowed: Days 1 to 18 (heaps, Day 18).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 30 stones, each weighing 1 to 1000 [Likely].
- Re-sorting every round is O(n^2 log n), trivial at n = 30; the problem exists to practise the heap pattern [Certain].

**Common wrong turn here:** trying to pair stones cleverly in advance; the rule is a fixed simulation.

## 2. Contract
- **Input:** `stones`.
- **Output:** the weight of the last remaining stone after repeatedly smashing the two heaviest (equal weights destroy both; otherwise the heavier loses the lighter's weight), or 0 if none remain [Certain].
- **Edge cases the output must handle:**
  - one stone;
  - two equal stones (0);
  - an odd number of equal stones.

**Common wrong turn here:** returning `None` or an empty value instead of 0.

## 3. Brute force
Sort each round, smash the last two, put back the difference. Time O(n^2 log n), space O(n) [Certain].

**Common wrong turn here:** inserting a zero-weight stone back.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** scanning for the two largest each round (O(n^2)), fine here but not the pattern.

## 5. Redundancy
> Re-sorting orders every stone each round, though each round only needs the two heaviest, which a max-heap gives in O(log n).

**Common wrong turn here:** "sorting repeats" without naming the two-largest query.

## 6. Tool and invariant
> A max-heap (negated values in Python) holds the current stones; pop the two heaviest, push their positive difference, repeat until at most one remains.

**Common wrong turn here:** forgetting to negate when pushing back the difference.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `heap = [−s for s in stones]`; heapify.
2. While at least two: `y = −pop`, `x = −pop`; if `y > x`, push `−(y − x)`.
3. Return `−heap[0]` if non-empty, else 0.

| Input | Expected | What it catches |
|---|---|---|
| `stones = [2, 7, 4, 1, 8, 1]` | `1` | the ordinary case |
| `stones = [1]` | `1` | one stone |
| `stones = [2, 2]` | `0` | everything destroyed |
| `stones = [3, 7, 2]` | `2` | a difference that is smashed again |
| `stones = [10, 4, 2, 10]` | `2` | equal heaviest pair |
| `stones = [1, 1, 1]` | `1` | odd count of equal stones |

**Common wrong turn here:** no test ending with an empty heap.

## If you got stuck
- **At step 3:** a comprehension gap. Simulate the first test by hand.
- **At step 5:** the real algorithmic difficulty here is small: repeated "two largest" queries mean a max-heap.
- **At step 7:** an implementation problem. Negate consistently, and return 0 when empty.
