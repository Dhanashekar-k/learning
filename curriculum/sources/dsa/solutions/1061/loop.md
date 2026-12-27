# 1061. Lexicographically Smallest Equivalent String: model 7-step loop

[LeetCode 1061](https://leetcode.com/problems/lexicographically-smallest-equivalent-string/) · Day 40 · Tools allowed: Days 1 to 40 (union-find with a chosen representative, Days 25 and 40).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s1) = len(s2) ≤ 1000; 1 ≤ len(baseStr) ≤ 1000; lowercase letters [Likely].
- Only 26 letters, so any union-find or closure is tiny [Certain].

**Common wrong turn here:** mapping each letter only to its direct partner, ignoring transitivity.

## 2. Contract
- **Input:** `s1`, `s2` (s1[i] ≡ s2[i]), `baseStr`.
- **Output:** baseStr with each letter replaced by the smallest letter in its equivalence class [Certain].
- **Edge cases the output must handle:**
  - letters of baseStr not mentioned in s1 or s2 (unchanged);
  - chains that link a large letter to "a";
  - pairs of a letter with itself.

**Common wrong turn here:** union by rank, which loses the "smallest letter is the root" property unless handled separately.

## 3. Brute force
Repeatedly, for every pair (s1[i], s2[i]), set both letters' labels to the smaller of the two labels until nothing changes; map baseStr through the labels. Time O(26 · len(s1)), space O(26) [Certain].

**Common wrong turn here:** a single pass, which misses long chains.

## 4. Target complexity
O((len(s1) + len(baseStr)) · α(26)) [Certain].

**Common wrong turn here:** building a graph and running BFS for every character of baseStr.

## 5. Redundancy
> Label propagation re-reads every pair until stable, though union-find merges each pair once, and always attaching the larger root under the smaller one keeps each class's root equal to its smallest letter.

**Common wrong turn here:** "passes repeat" without the smallest-root rule.

## 6. Tool and invariant
> Union-find on 26 letters where the root of every set is its smallest letter: on union, make the larger root point to the smaller; then each letter of baseStr maps to find(letter).

**Common wrong turn here:** path compression without first finding both roots.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `parent = list(range(26))`.
2. For each pair: roots ra, rb; set `parent[max] = min`.
3. Map each baseStr letter to its root.

| Input | Expected | What it catches |
|---|---|---|
| `s1 = "parker", s2 = "morris", baseStr = "parser"` | `"makkek"` | the ordinary case |
| `s1 = "hello", s2 = "world", baseStr = "hold"` | `"hdld"` | chains |
| `s1 = "leetcode", s2 = "programs", baseStr = "sourcecode"` | `"aauaaaaada"` | large class |
| `s1 = "a", s2 = "b", baseStr = "c"` | `"c"` | untouched letter |
| `s1 = "abc", s2 = "bca", baseStr = "cab"` | `"aaa"` | cycle of equivalences |

**Common wrong turn here:** no test with a letter outside every class.

## If you got stuck
- **At step 3:** a comprehension gap. Group the letters of the first test into classes.
- **At step 5:** the real algorithmic difficulty here is small: keep the smallest letter as the root.
- **At step 7:** an implementation problem. Attach the larger root under the smaller.
