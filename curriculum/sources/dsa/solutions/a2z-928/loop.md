# Longest Substring With At Most K Distinct Characters: model 7-step loop

[Longest Substring with At Most K Distinct Characters (LeetCode 340, Striver A2Z item)](https://leetcode.com/problems/longest-substring-with-at-most-k-distinct-characters/) · Day 5, optional · Tools allowed: Days 1 to 5 (sliding window, Day 5)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

LeetCode 340 is a premium problem; its exact limits were not checked [Unclear].

## 1. Constraints
- 1 ≤ len(s) ≤ 5·10^4; 0 ≤ k ≤ 50 [Unclear].
- A sliding window is O(n) [Certain].

**Common wrong turn here:** handling k = 0 by accident (the answer is 0).

## 2. Contract
- **Input:** `s`, k.
- **Output:** the length of the longest substring with at most k distinct characters [Certain].
- **Edge cases the output must handle:**
  - k = 0 (0);
  - k ≥ distinct characters in s (len(s));
  - one character repeated.

**Common wrong turn here:** exactly k distinct instead of at most k.

## 3. Brute force
For every start, extend while distinct count ≤ k. Time O(n^2), space O(alphabet) [Certain].

**Common wrong turn here:** counting distinct characters by rebuilding a set each step (O(n^3)).

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** binary search on length.

## 5. Redundancy
> Restarting at every start rescans the same characters, though the window can keep its counts and drop characters from the left only when the distinct count exceeds k.

**Common wrong turn here:** not naming the counts kept across steps.

## 6. Tool and invariant
> The window [l, r] has at most k distinct characters; after adding s[r], shrink while the count dict has more than k keys.

**Common wrong turn here:** not deleting keys whose count reaches zero.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. count = {}, l = 0.
2. Add s[r]; shrink while len(count) > k.
3. best = max(best, r − l + 1).

| Input | Expected | What it catches |
|---|---|---|
| `s = "eceba", k = 2` | `3` | the ordinary case |
| `s = "aa", k = 1` | `2` | one character |
| `s = "abc", k = 0` | `0` | k = 0 |
| `s = "abc", k = 5` | `3` | k larger than distinct |

**Common wrong turn here:** no k = 0 test.

## If you got stuck
- **At step 3:** a comprehension gap. Find the best window in 'eceba'.
- **At step 5:** the real algorithmic difficulty. What does the window keep between steps?
- **At step 7:** an implementation problem. Delete zero-count keys.
