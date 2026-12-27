# 28. Find the Index of the First Occurrence in a String: model 7-step loop

[LeetCode 28](https://leetcode.com/problems/find-the-index-of-the-first-occurrence-in-a-string/) · Day 37 · Tools allowed: Days 1 to 37 (prefix function / KMP, rolling hash and Z-function, Day 37).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(haystack), len(needle) ≤ 10^4, lowercase [Likely].
- Naive matching is O(n·m) = 10^8 in the worst case ("aaa…ab"); KMP is O(n + m) [Certain].

**Common wrong turn here:** assuming naive matching is always fast because random text mismatches early.

## 2. Contract
- **Input:** `haystack`, `needle`.
- **Output:** the first index where needle occurs in haystack, or −1 [Certain].
- **Edge cases the output must handle:**
  - needle longer than haystack;
  - a match at index 0 or at the very end;
  - overlapping partial matches ("aaaaab" with "aab").

**Common wrong turn here:** after a mismatch, restarting the needle at the haystack position where the mismatch happened, which skips matches.

## 3. Brute force
Try every start i and compare up to m characters. Time O(n·m), space O(1) [Certain].

**Common wrong turn here:** looping i to n − 1 instead of n − m.

## 4. Target complexity
O(n + m) time, O(m) space [Certain].

**Common wrong turn here:** rolling hash without checking candidate matches, which can report a false match.

## 5. Redundancy
> After a mismatch the naive method forgets the characters it just matched, though those characters are a prefix of the needle, so the needle's own prefix function says how far the match can be kept.

**Common wrong turn here:** "comparisons repeat" without naming the prefix function.

## 6. Tool and invariant
> Scan the haystack keeping j = length of the longest needle prefix that ends at the current position; on a mismatch, fall back `j = π[j − 1]` until the next character matches or j = 0; a match is found when j reaches m.

**Common wrong turn here:** advancing the haystack index on a fallback step.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Build π for the needle.
2. Scan the haystack with j as above; when j == m, return i − m + 1.
3. Return −1.

| Input | Expected | What it catches |
|---|---|---|
| `haystack = "sadbutsad", needle = "sad"` | `0` | match at the start |
| `haystack = "leetcode", needle = "leeto"` | `-1` | no match |
| `haystack = "a", needle = "a"` | `0` | equal strings |
| `haystack = "aaa", needle = "aaaa"` | `-1` | needle longer |
| `haystack = "mississippi", needle = "issip"` | `4` | partial matches |
| `haystack = "aaaaab", needle = "aab"` | `3` | fallback keeps progress |

**Common wrong turn here:** no test with overlapping partial matches.

## If you got stuck
- **At step 3:** a comprehension gap. Run the naive search on "aaaaab" / "aab" and count comparisons.
- **At step 5:** the real algorithmic difficulty. What does the needle's own structure tell you after a mismatch?
- **At step 7:** an implementation problem. Fall back with a while loop; never move i backwards.
