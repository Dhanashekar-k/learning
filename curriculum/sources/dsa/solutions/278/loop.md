# 278. First Bad Version: model 7-step loop

[LeetCode 278](https://leetcode.com/problems/first-bad-version/) · Day 10, optional · Tools allowed: Days 1 to 10 (binary search on boundaries, Day 10)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ bad ≤ n ≤ 2^31 − 1 [Likely].
- A linear scan can need 2·10^9 calls; binary search needs about 31 [Certain].

**Common wrong turn here:** (lo + hi) overflow in fixed-width languages (not an issue in Python, but worth saying).

## 2. Contract
- **Input:** n and the API `isBadVersion(v)`.
- **Output:** the first bad version [Certain].
- **Edge cases the output must handle:**
  - the first version is bad;
  - only the last version is bad;
  - n = 1.

**Common wrong turn here:** returning the last good version.

## 3. Brute force
Call isBadVersion(1), (2), … until true. Time O(n) calls, space O(1) [Certain].

**Common wrong turn here:** starting from 0.

## 4. Target complexity
O(log n) calls [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Testing versions one by one ignores that badness is monotone (all versions after the first bad one are bad), so each call can discard half the range.

**Common wrong turn here:** not naming the monotone predicate.

## 6. Tool and invariant
> The first bad version is always in [lo, hi]: if isBadVersion(mid) then hi = mid, else lo = mid + 1.

**Common wrong turn here:** hi = mid − 1 on a bad mid, which can skip the answer.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. lo, hi = 1, n.
2. Halve with the predicate.
3. Return lo.

| Input | Expected | What it catches |
|---|---|---|
| `n = 5, bad = 4` | `4` | the ordinary case |
| `n = 1, bad = 1` | `1` | n = 1 |
| `n = 10, bad = 1` | `1` | first is bad |
| `n = 10, bad = 10` | `10` | last is bad |

**Common wrong turn here:** no 'first is bad' test.

## If you got stuck
- **At step 3:** a comprehension gap. Which versions are bad when bad = 4?
- **At step 5:** the real algorithmic difficulty. Why does one call discard half?
- **At step 7:** an implementation problem. Keep mid when it is bad.
