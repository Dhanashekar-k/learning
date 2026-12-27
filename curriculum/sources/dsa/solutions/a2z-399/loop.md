# Sort Characters by Frequency: model 7-step loop

[Sort Characters by Frequency (LeetCode 451, Striver A2Z item)](https://leetcode.com/problems/sort-characters-by-frequency/) · Day 3, optional · Tools allowed: Days 1 to 3 (hash maps, sets and counting, Day 3)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s) ≤ 5·10^5; letters and digits [Likely].
- Counting is O(n); sorting at most 62 distinct characters is negligible [Certain].

**Common wrong turn here:** sorting the whole string with a key that recounts, O(n^2).

## 2. Contract
- **Input:** `s`.
- **Output:** the characters of s rearranged by decreasing frequency, equal characters grouped; any order among ties is accepted [Certain].
- **Edge cases the output must handle:**
  - ties in frequency (any grouped order);
  - case matters ('A' and 'a' differ);
  - one character.

**Common wrong turn here:** interleaving tied characters (they must stay grouped).

## 3. Brute force
Repeatedly pick the most frequent remaining character by counting with str.count, append all of it, and remove it. Time O(d · n), space O(n) [Certain].

**Common wrong turn here:** treating upper and lower case as the same letter.

## 4. Target complexity
O(n + d log d) [Certain].

**Common wrong turn here:** a heap over characters (fine, but sorting d ≤ 62 keys is simpler).

## 5. Redundancy
> Recounting the remaining string for each character repeats the counting pass, though one Counter gives every frequency at once and sorting the distinct characters orders them.

**Common wrong turn here:** not naming the single counting pass.

## 6. Tool and invariant
> Count once; emit each character c repeated cnt[c] times in order of decreasing cnt.

**Common wrong turn here:** emitting each character once.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. cnt = Counter(s).
2. Sort characters by count descending.
3. Join c * cnt[c].

| Input | Expected | What it catches |
|---|---|---|
| `s = "tree"` | `"eert"` | the ordinary case ("eetr" is also accepted) |
| `s = "cccaaa"` | `"cccaaa"` | tie ("aaaccc" accepted) |
| `s = "Aabb"` | `"bbAa"` | case matters ("bbaA" accepted) |
| `s = "z"` | `"z"` | one character |

**Common wrong turn here:** no case-sensitivity test.

## If you got stuck
- **At step 3:** a comprehension gap. Count the letters of 'tree'.
- **At step 5:** the real algorithmic difficulty. What does one counting pass give?
- **At step 7:** an implementation problem. Emit each character as many times as it occurs.
