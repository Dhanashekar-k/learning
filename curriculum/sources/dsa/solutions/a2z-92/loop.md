# Find square root of a number: model 7-step loop

[Find square root of a number (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/square-root/1) · Day 11, optional · Tools allowed: Days 1 to 11 (binary search on the answer, Day 11)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: return ⌊√n⌋ for n ≥ 1; signature `floorSqrt(self, n)` [Unclear]. This is LeetCode 69 under another name.

## 1. Constraints
- 1 ≤ n ≤ 10^9 or so [Unclear].
- Binary search is O(log n) [Certain].

**Common wrong turn here:** floating-point sqrt for large n, which can round the wrong way near perfect squares.

## 2. Contract
- **Input:** n.
- **Output:** ⌊√n⌋ [Certain].
- **Edge cases the output must handle:**
  - n = 1;
  - perfect squares;
  - one below a perfect square.

**Common wrong turn here:** rounding to the nearest integer.

## 3. Brute force
Increase r while (r + 1)^2 ≤ n. Time O(√n), space O(1) [Certain].

**Common wrong turn here:** starting at r = 1 without checking 1 itself.

## 4. Target complexity
O(log n) [Certain].

**Common wrong turn here:** nothing needed beyond binary search.

## 5. Redundancy
> Stepping r by one tests every candidate, though r² ≤ n is monotone in r, so binary search on the answer finds its last true value.

**Common wrong turn here:** not naming the predicate.

## 6. Tool and invariant
> Search [1, n] for the last r with r · r ≤ n, using the upper middle so lo = mid always progresses.

**Common wrong turn here:** the lower middle with lo = mid.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. lo, hi = 1, n.
2. Upper-middle binary search on r · r ≤ n.
3. Return lo.

| Input | Expected | What it catches |
|---|---|---|
| `n = 5` | `2` | the ordinary case |
| `n = 4` | `2` | perfect square |
| `n = 1` | `1` | one |
| `n = 99` | `9` | just below a square |

**Common wrong turn here:** no perfect-square test.

## If you got stuck
- **At step 3:** a comprehension gap. Why is ⌊√5⌋ = 2?
- **At step 5:** the real algorithmic difficulty. Which predicate is monotone?
- **At step 7:** an implementation problem. Upper middle.
