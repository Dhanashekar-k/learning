# 1044. Longest Duplicate Substring: model 7-step loop

[LeetCode 1044](https://leetcode.com/problems/longest-duplicate-substring/) · Day 37, optional · Tools allowed: Days 1 to 37 (prefix function, rolling hash and Z, Day 37)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 2 ≤ n ≤ 3 · 10^4, lowercase [Likely].
- Binary search on length with rolling hashes: O(n log n) expected [Certain].

**Common wrong turn here:** comparing all pairs of substrings.

## 2. Contract
- **Input:** `s`.
- **Output:** any longest substring that occurs at least twice (occurrences may overlap), or "" [Certain].
- **Edge cases the output must handle:**
  - no repeat ("");
  - all one letter;
  - overlapping occurrences.

**Common wrong turn here:** requiring non-overlapping occurrences.

## 3. Brute force
For each length from n − 1 down, put every substring of that length in a set and stop at the first repeat. Time O(n³), space O(n²) [Certain].

**Common wrong turn here:** starting from short lengths and returning the first found.

## 4. Target complexity
O(n log n) expected [Certain].

**Common wrong turn here:** O(n) with a suffix automaton or suffix array + LCP (not in the plan).

## 5. Redundancy
> Checking every length separately wastes work, because if a duplicate of length L exists so does one of length L − 1, so binary search needs only log n length checks, each done in O(n) with rolling hashes.

**Common wrong turn here:** not naming the monotonicity in L.

## 6. Tool and invariant
> find(L) returns a start of a repeated length-L substring or −1; hash equality is confirmed by comparing the substrings, so collisions never give a wrong answer.

**Common wrong turn here:** trusting hash equality without comparing.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Prefix hashes and powers mod 2^61 − 1.
2. Binary search L in [1, n − 1] with find(L).
3. Return the substring for the largest L found.

| Input | Expected | What it catches |
|---|---|---|
| `s = "banana"` | `"ana"` | overlapping |
| `s = "abcd"` | `""` | no repeat |
| `s = "aaaa"` | `"aaa"` | one letter |
| `s = "abab"` | `"ab"` | two copies |

**Common wrong turn here:** no no-repeat test.

## If you got stuck
- **At step 3:** a comprehension gap. List the repeated substrings of 'banana'.
- **At step 5:** the real algorithmic difficulty. If length 3 repeats, what about length 2?
- **At step 7:** an implementation problem. Confirm hash hits by comparison.
