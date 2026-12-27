# 1392. Longest Happy Prefix: model 7-step loop

[LeetCode 1392](https://leetcode.com/problems/longest-happy-prefix/) · Day 37 · Tools allowed: Days 1 to 37 (prefix function and rolling hash, Day 37).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s) ≤ 10^5, lowercase [Likely].
- Trying each length with a string comparison is O(n^2) = 10^10 worst case: too slow. The prefix function is O(n) [Certain].

**Common wrong turn here:** including the whole string as its own prefix.

## 2. Contract
- **Input:** `s`.
- **Output:** the longest proper prefix of s that is also a suffix (empty string if none) [Certain].
- **Edge cases the output must handle:**
  - one character ("");
  - all equal characters (n − 1 of them);
  - overlapping prefix and suffix.

**Common wrong turn here:** requiring the prefix and suffix not to overlap.

## 3. Brute force
For L from n − 1 down to 1, return s[:L] if it equals s[n − L:]. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** starting at L = n.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** a suffix array.

## 5. Redundancy
> Comparing each candidate length from scratch repeats character comparisons, though the prefix function computes the longest border of every prefix by reusing borders of shorter prefixes, and its last value is the answer.

**Common wrong turn here:** "comparisons repeat" without the border recurrence.

## 6. Tool and invariant
> π[i] = length of the longest proper border of s[:i + 1]; it is built by extending the previous border when the next characters match, else falling back through shorter borders; the answer is s[:π[n − 1]].

**Common wrong turn here:** falling back to 0 directly instead of through π[k − 1].

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Build π.
2. `L = π[n − 1]`.
3. Return `s[:L]`.

| Input | Expected | What it catches |
|---|---|---|
| `s = "level"` | `"l"` | the ordinary case |
| `s = "ababab"` | `"abab"` | overlapping border |
| `s = "a"` | `""` | one character |
| `s = "aaaa"` | `"aaa"` | all equal |
| `s = "abc"` | `""` | no border |

**Common wrong turn here:** no overlap test.

## If you got stuck
- **At step 3:** a comprehension gap. List every prefix of "ababab" that is also a suffix.
- **At step 5:** the real algorithmic difficulty. How does the border of s[:i] help find the border of s[:i + 1]?
- **At step 7:** an implementation problem. Fall back through π, not straight to 0.
