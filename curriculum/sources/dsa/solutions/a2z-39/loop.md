# Left Rotate Array by K Places: model 7-step loop

[Left Rotate Array by K Places (Striver A2Z item; links to LeetCode 189)](https://leetcode.com/problems/rotate-array/) · Day 2, optional · Tools allowed: Days 1 to 2 (loops, arithmetic, lists and strings from the Python fluency course); the reversal trick reuses Day 4's two-index swap

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

LeetCode 189 rotates right by k; rotating left by k is the same as rotating right by n − k. Signature chosen here: `rotateLeft(self, nums, k)` modifying nums in place, with k ≥ 0 possibly larger than n [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5; 0 ≤ k ≤ 10^9 [Unclear].
- Rotating one place k times is O(n · k): far too slow; reversal is O(n) [Certain].

**Common wrong turn here:** rotating by one place k times.

## 2. Contract
- **Input:** `nums` (modified in place) and k.
- **Output:** nothing; nums becomes nums[k mod n], …, followed by the first k mod n elements [Certain].
- **Edge cases the output must handle:**
  - k = 0 or a multiple of n (unchanged);
  - k > n;
  - n = 1.

**Common wrong turn here:** not reducing k modulo n.

## 3. Brute force
Build the rotated copy `nums[k:] + nums[:k]` after k %= n and write it back. Time O(n), space O(n) [Certain].

**Common wrong turn here:** slicing without k %= n, which breaks for k > n.

## 4. Target complexity
O(n) time, O(1) extra space [Certain].

**Common wrong turn here:** the juggling (cycle) method is also O(n) but harder to get right.

## 5. Redundancy
> The copy stores the whole array, though three in-place reversals (first k, the rest, then everything) produce the same order with two indices.

**Common wrong turn here:** not explaining why three reversals rotate.

## 6. Tool and invariant
> Reversing A then B gives Aʳ Bʳ; reversing the whole gives (Aʳ Bʳ)ʳ = B A, which is the left rotation when A is the first k elements.

**Common wrong turn here:** reversing the whole array first, which gives a right rotation.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. k %= n.
2. Reverse nums[0:k], then nums[k:n], then the whole list.
3. Return nothing.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 3, 4, 5, 6, 7], k = 2` | `[3, 4, 5, 6, 7, 1, 2]` | the ordinary case |
| `nums = [1, 2, 3], k = 3` | `[1, 2, 3]` | k equals n |
| `nums = [1, 2, 3], k = 4` | `[2, 3, 1]` | k larger than n |
| `nums = [5], k = 7` | `[5]` | one element |
| `nums = [1, 2], k = 0` | `[1, 2]` | k zero |

**Common wrong turn here:** no k > n test.

## If you got stuck
- **At step 3:** a comprehension gap. Rotate the first test by hand.
- **At step 5:** the real algorithmic difficulty. What does reversing two blocks and then the whole do?
- **At step 7:** an implementation problem. Reduce k modulo n first.
