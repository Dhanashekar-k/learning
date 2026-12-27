# 49. Group Anagrams: model 7-step loop

[LeetCode 49](https://leetcode.com/problems/group-anagrams/) · Day 3, core · Tools allowed: Days 1 to 3 (hash maps and sets with their four moves: membership, counting, complement lookup, canonical key).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^4 strings, each of length 0 to 100, lowercase letters only [Likely].
- Total characters ≤ 10^6, so O(total · log L) or O(total) fits; comparing every pair of strings (5·10^7 pairs, each up to 100 characters) does not [Certain].

**Common wrong turn here:** missing that strings may be empty, which matters for how you build keys.

## 2. Contract
- **Input:** a list of strings `strs`.
- **Output:** a list of groups, each group holding all strings that are anagrams of each other; groups and their members in any order [Certain].
- **Edge cases the output must handle:**
  - empty strings (`[""]` gives `[[""]]`, and several empty strings form one group);
  - duplicate strings belong to the same group, each copy kept;
  - a single string;
  - different strings whose letter sums or lengths coincide but which are not anagrams (`"ac"`, `"bb"`).

**Common wrong turn here:** removing duplicate strings, which drops members of a group.

## 3. Brute force
For each string, compare it with one representative of every existing group (sort or count both) and append it to the matching group, or start a new one. Time O(n·g·L log L), O(n^2·L log L) when most groups are singletons [Certain].

**Common wrong turn here:** comparing each string with every other string instead of with group representatives, which also produces overlapping groups.

## 4. Target complexity
O(n·L log L) with sorted keys, or O(n·L) with count keys [Certain].

**Common wrong turn here:** aiming below O(total characters); every character must be read.

## 5. Redundancy
> The brute force compares each new string against every existing group, though all anagrams share one canonical key that a hash map can look up directly.

**Common wrong turn here:** blaming the sorting inside the comparison; the waste is the number of comparisons, not their cost.

## 6. Tool and invariant
> A dict from canonical key to group, where the key is the sorted letters (or the 26-letter count tuple); two strings get the same key exactly when they are anagrams, so each group is one dict entry.

**Common wrong turn here:** using a weak key such as the sum of letter codes or the set of letters, which collides for non-anagrams (`"ac"` and `"bb"`, or `"ab"` and `"aab"`).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `groups = {}`.
2. For each string `s`: compute `key = "".join(sorted(s))` (or the count tuple); append `s` to `groups[key]`.
3. Return the list of the dict's values.

| Input | Expected | What it catches |
|---|---|---|
| `strs = ["eat", "tea", "tan", "ate", "nat", "bat"]` | `[["bat"], ["nat", "tan"], ["ate", "eat", "tea"]]` | the ordinary case (order does not matter) |
| `strs = [""]` | `[[""]]` | an empty string |
| `strs = ["", ""]` | `[["", ""]]` | duplicates, both kept |
| `strs = ["ac", "bb"]` | `[["ac"], ["bb"]]` | a weak key (letter sum) would merge them |
| `strs = ["ab", "aab", "ba"]` | `[["aab"], ["ab", "ba"]]` | a set-of-letters key would merge them |

**Common wrong turn here:** using a list as the dict key (unhashable); the key must be a string or a tuple.

## If you got stuck
- **At step 3:** a comprehension gap. Write by hand which strings go together in the first example and what they have in common: the same letters with the same counts.
- **At step 5:** the real algorithmic difficulty. The move is "canonical key": find a value that is equal exactly for members of the same group, then group by it.
- **At step 7:** an implementation problem. Usually an unhashable key, or a key that is not canonical; test `["ac", "bb"]` and `["ab", "aab"]`.
