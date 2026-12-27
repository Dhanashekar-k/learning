# 875. Koko Eating Bananas: model 7-step loop

[LeetCode 875](https://leetcode.com/problems/koko-eating-bananas/) · Day 11, core · Tools allowed: Days 1 to 11 (binary search on the answer space).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^4 piles, each up to 10^9 bananas; n ≤ h ≤ 10^9 [Likely].
- Trying every speed from 1 up is O(max·n) = 10^13: impossible. log2(10^9) ≈ 30 checks of O(n) each is 3·10^5 steps [Certain].
- h ≥ n guarantees that speed max(piles) always works [Certain].

**Common wrong turn here:** trying to compute the speed directly with a formula such as total / h, which ignores that a pile's hour cannot be shared.

## 2. Contract
- **Input:** `piles` and `h` hours.
- **Output:** the smallest integer speed k such that eating `ceil(p / k)` hours per pile totals at most h [Certain].
- **Edge cases the output must handle:**
  - h equal to the number of piles (speed = max pile);
  - very large h (speed 1);
  - one huge pile;
  - piles not divisible by k (rounding up).

**Common wrong turn here:** using `p // k` (rounding down) for a pile's hours.

## 3. Brute force
For k = 1, 2, ..., compute the hours needed and return the first k that fits. Time O(max(piles)·n), space O(1) [Certain].

**Common wrong turn here:** starting at k = 0 (division by zero).

## 4. Target complexity
O(n log max(piles)) [Certain].

**Common wrong turn here:** sorting the piles, which does not help: the check sums over all piles anyway.

## 5. Redundancy
> The brute force tests every speed in order, though feasibility is monotone (if speed k fits, every faster speed fits), so one test at a middle speed rules out half of the candidates.

**Common wrong turn here:** "the hours sum is slow"; each check is O(n), the number of checks is the issue.

## 6. Tool and invariant
> Binary search for the first speed in `[1, max(piles)]` where `hours(k) <= h`: speeds below `lo` are known too slow and speeds from `hi` on are known to fit, and `hours(k)` is non-increasing in k.

**Common wrong turn here:** searching between `min(piles)` and `max(piles)`, which misses answers below the smallest pile.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `hours(k) = sum((p + k − 1) // k for p in piles)`.
2. `lo, hi = 1, max(piles)`; while `lo < hi`: `mid`; if `hours(mid) <= h`, `hi = mid`; else `lo = mid + 1`.
3. Return `lo`.

| Input | Expected | What it catches |
|---|---|---|
| `piles = [3, 6, 7, 11], h = 8` | `4` | the ordinary case |
| `piles = [30, 11, 23, 4, 20], h = 5` | `30` | h = number of piles |
| `piles = [30, 11, 23, 4, 20], h = 6` | `23` | one spare hour |
| `piles = [1], h = 1` | `1` | the smallest input |
| `piles = [1000000], h = 2` | `500000` | one large pile |
| `piles = [312884470], h = 312884469` | `2` | rounding up matters |

**Common wrong turn here:** testing without a huge pile, where an O(max) loop looks fine.

## If you got stuck
- **At step 3:** a comprehension gap. Compute hours for speeds 3, 4 and 5 in the first example.
- **At step 5:** the real algorithmic difficulty. Ask "if speed k works, does k + 1 work?" Yes: that monotone yes/no question over speeds is what the lesson searches.
- **At step 7:** an implementation problem. Ceiling division and the range `[1, max(piles)]`.
