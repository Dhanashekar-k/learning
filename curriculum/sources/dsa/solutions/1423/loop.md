# 1423. Maximum Points You Can Obtain from Cards: model 7-step loop

[LeetCode 1423](https://leetcode.com/problems/maximum-points-you-can-obtain-from-cards/) · Day 34 (mixed set) · Tools allowed: Days 1 to 34 (sliding window, Day 5; prefix sums, Day 6).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; 1 ≤ cardPoints[i] ≤ 10^4; 1 ≤ k ≤ n [Likely].
- Choosing left or right at each of k steps is 2^k sequences; only k + 1 outcomes are distinct. O(k) or O(n) [Certain].

**Common wrong turn here:** greedily taking the larger end each time, which fails on [1, 79, 80, 1, 1, 1, 200, 1] with k = 3.

## 2. Contract
- **Input:** `cardPoints` and k; each step takes one card from the left end or the right end.
- **Output:** the largest total of the k cards taken [Certain].
- **Edge cases the output must handle:**
  - k = n (take everything);
  - k = 1 (the larger end);
  - the best mix uses both ends.

**Common wrong turn here:** forgetting that the order of picks does not matter, only how many come from each end.

## 3. Brute force
Recursively take from the left or the right k times. Time O(2^k), space O(k) [Certain].

**Common wrong turn here:** memoising on (left index, right index) without noticing that one index determines the other.

## 4. Target complexity
O(k) time, O(1) space [Certain].

**Common wrong turn here:** building full prefix and suffix arrays of length n when only k entries matter.

## 5. Redundancy
> The pick sequences differ only in how many cards come from the left (0 to k), so there are just k + 1 candidate totals, and each differs from the next by moving one card from the right end to the left end.

**Common wrong turn here:** "sequences are many" without reducing to the split count.

## 6. Tool and invariant
> Start with the first k cards; for i = 1..k, drop the card at position k − i from the left part and add the card at position n − i from the right; track the best total; equivalently, the untaken cards form a window of length n − k with the smallest sum.

**Common wrong turn here:** off-by-one when stepping the right side's index.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `cur = sum(cardPoints[:k])`, `best = cur`.
2. For i = 1..k: `cur += cardPoints[n − i] − cardPoints[k − i]`; update best.
3. Return `best`.

| Input | Expected | What it catches |
|---|---|---|
| `cardPoints = [1, 2, 3, 4, 5, 6, 1], k = 3` | `12` | the ordinary case |
| `cardPoints = [2, 2, 2], k = 2` | `4` | ties |
| `cardPoints = [9, 7, 7, 9, 7, 7, 9], k = 7` | `55` | take everything |
| `cardPoints = [1, 1000, 1], k = 1` | `1` | the middle is unreachable |
| `cardPoints = [1, 79, 80, 1, 1, 1, 200, 1], k = 3` | `202` | greedy by larger end fails |

**Common wrong turn here:** no test where greedy fails.

## If you got stuck
- **At step 3:** a comprehension gap. List the four possible splits for the first test.
- **At step 5:** the real algorithmic difficulty. What decides the total: the order of picks or the split?
- **At step 7:** an implementation problem. Swap one card per step, from left part to right part.
