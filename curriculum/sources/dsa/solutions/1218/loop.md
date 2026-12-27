# 1218. Longest Arithmetic Subsequence of Given Difference: model 7-step loop

[LeetCode 1218](https://leetcode.com/problems/longest-arithmetic-subsequence-of-given-difference/) · Day 34 (mixed set) · Tools allowed: Days 1 to 34 (hash maps, Day 3; subsequence DP, Day 30).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; −10^4 ≤ arr[i], difference ≤ 10^4 [Likely].
- The O(n^2) DP is 5·10^9 pairs: too slow. A hash map keyed by value is O(n) [Certain].

**Common wrong turn here:** the generic LIS-style O(n^2) loop over earlier indices.

## 2. Contract
- **Input:** `arr` and `difference`.
- **Output:** the length of the longest subsequence whose consecutive elements differ by exactly difference [Certain].
- **Edge cases the output must handle:**
  - difference 0 (count of the most frequent value);
  - negative difference;
  - no two elements fit (1).

**Common wrong turn here:** requiring the subsequence to be contiguous.

## 3. Brute force
`best[i] = 1 + max(best[j])` over earlier j with `arr[j] = arr[i] − difference`. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** extending from the first matching j only.

## 4. Target complexity
O(n) time and space [Certain].

**Common wrong turn here:** sorting, which destroys the subsequence order.

## 5. Redundancy
> For each element the brute force scans every earlier index, though all that matters is the best length ending at the value arr[i] − difference so far, which a dictionary keyed by value holds.

**Common wrong turn here:** "scans repeat" without keying by value instead of index.

## 6. Tool and invariant
> `best[v]` = longest valid subsequence so far ending with value v; for each x in order, `best[x] = best.get(x − difference, 0) + 1`.

**Common wrong turn here:** taking `max(best[x], …)`, unnecessary because the newer x can always reuse everything the older x could.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `best = {}`.
2. For each x: `best[x] = best.get(x − difference, 0) + 1`.
3. Return `max(best.values())`.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [1, 2, 3, 4], difference = 1` | `4` | the ordinary case |
| `arr = [1, 3, 5, 7], difference = 1` | `1` | nothing fits |
| `arr = [1, 5, 7, 8, 5, 3, 4, 2, 1], difference = -2` | `4` | negative difference, repeated values |
| `arr = [3], difference = 5` | `1` | one element |
| `arr = [2, 2, 2], difference = 0` | `3` | zero difference |

**Common wrong turn here:** no zero-difference test, where x − difference is x itself.

## If you got stuck
- **At step 3:** a comprehension gap. Find the length-4 subsequence in the third test.
- **At step 5:** the real algorithmic difficulty here is small: the previous element's value is known exactly.
- **At step 7:** an implementation problem. Read best[x − difference] before writing best[x] (they coincide when difference is 0).
