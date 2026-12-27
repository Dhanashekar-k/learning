# Number of distinct substrings in a string: model 7-step loop

[Count of distinct substrings (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/count-of-distinct-substrings/1) · Day 26, optional · Tools allowed: Days 1 to 26 (tries, Day 26); the suffix automaton in Approach 2 is not in the plan

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: count the distinct substrings of s including the empty substring (so "ab" gives 4); signature `countDistinctSubstring(self, s)` [Unclear]. If the site excludes the empty string, subtract 1.

## 1. Constraints
- 1 ≤ |s| ≤ 1000, lowercase [Unclear].
- There are up to n(n + 1)/2 ≈ 5 · 10^5 substrings; a trie of suffixes is O(n²), a suffix automaton O(n) [Certain].

**Common wrong turn here:** hashing every substring as a string (O(n³) characters).

## 2. Contract
- **Input:** `s`.
- **Output:** the number of distinct substrings, the empty one included [Certain].
- **Edge cases the output must handle:**
  - all letters equal (n + 1);
  - all letters distinct (n(n + 1)/2 + 1);
  - one letter (2).

**Common wrong turn here:** forgetting the empty substring (or adding it twice).

## 3. Brute force
Put every substring in a set. Time and space O(n³) characters [Certain].

**Common wrong turn here:** ranges that skip the last character.

## 4. Target complexity
O(n²) with a trie, O(n) with a suffix automaton [Certain].

**Common wrong turn here:** nothing below O(n) since s must be read.

## 5. Redundancy
> The set stores each substring separately though substrings starting at the same index share prefixes; inserting every suffix into a trie makes each distinct substring exactly one node.

**Common wrong turn here:** not naming the suffix trie.

## 6. Tool and invariant
> Every substring is a prefix of some suffix, so after inserting all suffixes the trie's nodes (root = empty string) are in one-to-one correspondence with distinct substrings.

**Common wrong turn here:** counting word ends instead of nodes.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Trie as a dict keyed by (node, character); nodes = 1 for the root.
2. Insert each suffix, creating nodes as needed.
3. Return the node count.

| Input | Expected | What it catches |
|---|---|---|
| `s = "ab"` | `4` | the ordinary case |
| `s = "ababa"` | `10` | repeats |
| `s = "aaa"` | `4` | all equal |
| `s = "a"` | `2` | one letter |

**Common wrong turn here:** no all-equal test.

## If you got stuck
- **At step 3:** a comprehension gap. List the distinct substrings of 'ababa'.
- **At step 5:** the real algorithmic difficulty. Which substrings share storage?
- **At step 7:** an implementation problem. Count trie nodes, root included.
