# Longest Bitonic Subsequence: model 7-step loop

[Longest Bitonic Subsequence](https://www.geeksforgeeks.org/problems/longest-bitonic-subsequence0824/1) (GeeksforGeeks, Striver A2Z item) · Day 49 (coverage) · Tools allowed: Days 1 to 49 (LIS DP, Day 30; LIS in n log n, Day 44).

The definition used here is the classic one: strictly increasing, then strictly decreasing, with either part allowed to be empty. The current GeeksforGeeks page may require both parts to be non-empty and return 0 otherwise [Unclear]; the last line of the solutions shows the one-line change for that variant. The method name `longestBitonicSequence(nums)` is chosen here [Unclear].

## 1. Constraints
- n up to about 10^3; values positive [Unclear].
- Subsets are 2^n; two LIS passes are O(n^2) or O(n log n) [Certain].

**Common wrong turn here:** allowing equal neighbours (the parts are strict).

## 2. Contract
- **Input:** `nums`.
- **Output:** the length of the longest subsequence that strictly increases to a peak and then strictly decreases [Certain].
- **Edge cases the output must handle:**
  - strictly increasing input (the whole array);
  - strictly decreasing input;
  - all equal (1).

**Common wrong turn here:** counting the peak twice.

## 3. Brute force
Try every subsequence and test the bitonic shape. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** testing "increasing or decreasing" only.

## 4. Target complexity
O(n^2), or O(n log n) [Certain].

**Common wrong turn here:** fixing the peak and running a fresh LIS for each, O(n^3).

## 5. Redundancy
> Enumerating subsequences ignores that a bitonic subsequence is an increasing run ending at its peak glued to a decreasing run starting there, so two LIS tables (from the left and from the right) give every peak's best in O(1).

**Common wrong turn here:** "subsequences are many" without splitting at the peak.

## 6. Tool and invariant
> `inc[i]` = longest strictly increasing subsequence ending at i; `dec[i]` = longest strictly decreasing subsequence starting at i; answer = max over i of inc[i] + dec[i] − 1.

**Common wrong turn here:** forgetting the −1 for the shared peak.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. inc by LIS from the left.
2. dec by LIS on the reversed array.
3. Combine at each peak.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 5, 3, 2]` | `5` | the ordinary case |
| `nums = [1, 11, 2, 10, 4, 5, 2, 1]` | `6` | the classic example |
| `nums = [1, 2, 3]` | `3` | increasing only |
| `nums = [5, 5, 5]` | `1` | all equal |
| `nums = [10, 20, 30, 40, 50, 40, 30, 20, 10, 20]` | `9` | a long peak |

**Common wrong turn here:** no all-equal test.

## If you got stuck
- **At step 3:** a comprehension gap. Find the length-6 subsequence in the second test.
- **At step 5:** the real algorithmic difficulty. Split at the peak.
- **At step 7:** an implementation problem. Subtract one for the shared peak.
