# 187. Repeated DNA Sequences: model 7-step loop

[LeetCode 187](https://leetcode.com/problems/repeated-dna-sequences/) · Day 37 · Tools allowed: Days 1 to 37 (hashing, Day 3; rolling hash / bit encoding, Days 36-37).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s) ≤ 10^5; letters A, C, G, T [Likely].
- Comparing every pair of windows is O(n^2); a set of windows is O(10 n) [Certain].

**Common wrong turn here:** reporting a sequence once per extra occurrence.

## 2. Contract
- **Input:** `s`.
- **Output:** every 10-letter substring that occurs more than once, each listed once, in any order [Certain].
- **Edge cases the output must handle:**
  - length below 11 (empty result);
  - overlapping occurrences ("AAAAAAAAAAA" has two);
  - a sequence occurring three or more times.

**Common wrong turn here:** missing overlapping occurrences.

## 3. Brute force
For each window, compare it with every later window. Time O(n^2 · 10), space O(output) [Certain].

**Common wrong turn here:** adding duplicates to the output.

## 4. Target complexity
O(n) with a 20-bit rolling code, O(10 n) with string slices [Certain].

**Common wrong turn here:** a general polynomial hash when 2 bits per letter encode a window exactly.

## 5. Redundancy
> Comparing windows pairwise repeats the same comparisons, though a set of windows already seen answers "have I seen this one?" in O(1), and consecutive windows share nine letters, so a 2-bit-per-letter code updates in O(1).

**Common wrong turn here:** "pairs are many" without a seen-set.

## 6. Tool and invariant
> Keep `seen` and `added`; for each window, if it is in seen and not yet added, add it to the output; with the 20-bit code, `code = ((code << 2) | val[c]) & (2^20 − 1)` holds exactly the last ten letters.

**Common wrong turn here:** forgetting the mask, so old letters stay in the code.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `seen, added = set(), set()`.
2. For each window (slice or rolling code): output it when seen once before and not yet output.
3. Return the output.

| Input | Expected | What it catches |
|---|---|---|
| `s = "AAAAACCCCCAAAAACCCCCCAAAAAGGGTTT"` | `["AAAAACCCCC", "CCCCCAAAAA"]` | the ordinary case |
| `s = "AAAAAAAAAAAAA"` | `["AAAAAAAAAA"]` | many overlaps, listed once |
| `s = "A"` | `[]` | shorter than 10 |
| `s = "AAAAAAAAAA"` | `[]` | one window only |
| `s = "AAAAAAAAAAA"` | `["AAAAAAAAAA"]` | two overlapping windows |

**Common wrong turn here:** comparing output order; the checker sorts.

## If you got stuck
- **At step 3:** a comprehension gap. How many windows does an 11-letter string have?
- **At step 5:** the real algorithmic difficulty here is small: a set of seen windows.
- **At step 7:** an implementation problem. Output each sequence once.
