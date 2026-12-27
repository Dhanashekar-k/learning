# 686. Repeated String Match: model 7-step loop

[LeetCode 686](https://leetcode.com/problems/repeated-string-match/) · Day 37 · Tools allowed: Days 1 to 37 (string matching, Day 37).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(a), len(b) ≤ 10^4, lowercase [Likely].
- Only two repeat counts can matter, so the cost is a substring search on about 2·10^4 characters [Certain].

**Common wrong turn here:** repeating a until it is "long enough" without a bound, and looping forever when b never fits.

## 2. Contract
- **Input:** `a`, `b`.
- **Output:** the smallest k such that b is a substring of a repeated k times, or −1 [Certain].
- **Edge cases the output must handle:**
  - b already inside a (k = 1);
  - b shorter than a but spanning the seam (k = 2);
  - a character of b not in a (−1).

**Common wrong turn here:** returning ⌈len(b)/len(a)⌉ without checking the seam case that needs one more copy.

## 3. Brute force
Try k = 1, 2, … up to len(b) // len(a) + 2, testing `b in a · k` with a naive matcher. Time O(k · (k·|a|) · |b|) worst case, space O(k·|a|) [Certain].

**Common wrong turn here:** stopping at len(b) // len(a) + 1.

## 4. Target complexity
O(|a| + |b|) with KMP, or one or two built-in searches [Certain].

**Common wrong turn here:** trying every k with a fresh string each time.

## 5. Redundancy
> Trying many k ignores that b, if it fits at all, starts within the first copy of a, so it lies inside q = ⌈|b|/|a|⌉ or q + 1 copies; only those two counts need checking.

**Common wrong turn here:** "trying all k" without bounding where b can start.

## 6. Tool and invariant
> With q = ⌈|b| / |a|⌉, answer q if b is in a·q, else q + 1 if b is in a·(q + 1), else −1.

**Common wrong turn here:** checking q + 2, which can never be needed.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `q = −(−len(b) // len(a))`.
2. Test b in a·q, then in a·(q + 1).
3. Return q, q + 1 or −1.

| Input | Expected | What it catches |
|---|---|---|
| `a = "abcd", b = "cdabcdab"` | `3` | the ordinary case |
| `a = "a", b = "aa"` | `2` | exact multiple |
| `a = "a", b = "a"` | `1` | equal strings |
| `a = "abc", b = "wxyz"` | `-1` | impossible |
| `a = "abc", b = "cabcabca"` | `4` | needs q + 1 copies |
| `a = "aa", b = "a"` | `1` | b shorter than a |

**Common wrong turn here:** no test that needs the extra copy.

## If you got stuck
- **At step 3:** a comprehension gap. Where in "abcabcabcabc" does "cabcabca" start?
- **At step 5:** the real algorithmic difficulty. Bound where b can start inside the repetition.
- **At step 7:** an implementation problem. Ceiling division; check exactly two counts.
