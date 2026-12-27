# 125. Valid Palindrome: model 7-step loop

[LeetCode 125](https://leetcode.com/problems/valid-palindrome/) · Day 4, core · Tools allowed: Days 1 to 4 (two pointers: converging from both ends).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Length up to 2·10^5; printable ASCII characters [Likely].
- O(n) is required just to read the input and is enough; the only thing to optimise is extra memory [Certain].

**Common wrong turn here:** assuming only letters appear; digits count as characters to compare, punctuation and spaces do not.

## 2. Contract
- **Input:** a string `s`.
- **Output:** `True` if, after lowercasing and keeping only letters and digits, the string reads the same both ways [Certain].
- **Edge cases the output must handle:**
  - nothing left after filtering (`" "`, `".,"`): `True`;
  - digits next to letters (`"0P"`: `False`, since 0 and p differ);
  - mixed case (`"Aa"`: `True`);
  - punctuation at the ends and in the middle.

**Common wrong turn here:** dropping digits along with punctuation, which makes `"0P"` look like `"p"`.

## 3. Brute force
Build the filtered lowercase string and compare it with its reverse. Time O(n), space O(n) [Certain].

**Common wrong turn here:** reversing the original string and comparing before filtering.

## 4. Target complexity
O(n) time: the brute force already meets it, so the remaining improvement is O(1) extra space [Certain].

**Common wrong turn here:** looking for something faster than O(n); every character may matter.

## 5. Redundancy
> The brute force copies the whole string just to compare each kept character with its mirror, though two indices can make those comparisons in place.

**Common wrong turn here:** calling the reverse "the waste" in time; it is O(n) and harmless, the cost is the O(n) copies.

## 6. Tool and invariant
> Two pointers converge from both ends, each skipping characters that are not letters or digits; everything outside `[lo, hi]` has already been matched in mirror pairs, so the string is a palindrome when the pointers meet without a mismatch.

**Common wrong turn here:** skipping with `if` instead of `while`, which compares a punctuation mark when two non-alphanumeric characters sit side by side.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `lo, hi = 0, len(s) - 1`.
2. While `lo < hi`: advance `lo` while it points at a non-alphanumeric character and `lo < hi`; retreat `hi` likewise.
3. If the lowercased characters differ, return `False`; otherwise move both pointers inward.
4. Return `True`.

| Input | Expected | What it catches |
|---|---|---|
| `s = "A man, a plan, a canal: Panama"` | `True` | case and punctuation are ignored |
| `s = "race a car"` | `False` | a real mismatch |
| `s = " "` | `True` | nothing left after filtering |
| `s = "0P"` | `False` | digits are compared, not dropped |
| `s = ".,"` | `True` | only punctuation |
| `s = "ab_a"` | `True` | an underscore is not alphanumeric |

**Common wrong turn here:** letting the skip loops run past each other (`lo > hi`), which then compares characters already matched.

## If you got stuck
- **At step 3:** a comprehension gap. Write the filtered string of the first example by hand; the rest is a palindrome test.
- **At step 5:** the real algorithmic difficulty here is small: once you see the comparison is mirror pairs, two pointers are the tool.
- **At step 7:** an implementation problem. Bound the skip loops by `lo < hi`, use `while` for skipping, and lowercase both sides before comparing.
