# 205. Isomorphic Strings: model 7-step loop

[LeetCode 205](https://leetcode.com/problems/isomorphic-strings/) · Day 3, optional · Tools allowed: Days 1 to 3 (hash maps, sets and counting, Day 3)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s) ≤ 5·10^4; len(t) == len(s); any ASCII characters [Likely].
- Two maps in one pass are O(n) [Certain].

**Common wrong turn here:** checking only that s maps consistently to t, which accepts two letters mapping to the same letter.

## 2. Contract
- **Input:** strings `s` and `t` of equal length.
- **Output:** `True` if a one-to-one character mapping turns s into t [Certain].
- **Edge cases the output must handle:**
  - two s letters wanting the same t letter (False);
  - one s letter wanting two t letters (False);
  - a letter mapping to itself.

**Common wrong turn here:** allowing a many-to-one mapping.

## 3. Brute force
For every pair of positions i < j, require s[i] == s[j] exactly when t[i] == t[j]. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** checking only adjacent positions.

## 4. Target complexity
O(n) time, O(alphabet) space [Certain].

**Common wrong turn here:** sorting the characters, which loses positions.

## 5. Redundancy
> The pair test compares every pair of positions, though a consistent bijection is fully described by one map s→t and one map t→s built in a single pass.

**Common wrong turn here:** keeping only the forward map.

## 6. Tool and invariant
> After position i, `fwd` and `bwd` are inverse partial maps agreeing with every earlier pair (s[k], t[k]); a pair that contradicts either map ends the scan with False.

**Common wrong turn here:** updating the maps before checking for a conflict.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Two empty dicts.
2. For each (a, b): fail if fwd[a] exists and ≠ b, or bwd[b] exists and ≠ a; else record both.
3. Return True.

| Input | Expected | What it catches |
|---|---|---|
| `s = "egg", t = "add"` | `True` | the ordinary case |
| `s = "foo", t = "bar"` | `False` | one letter to two |
| `s = "badc", t = "baba"` | `False` | two letters to one |
| `s = "a", t = "a"` | `True` | one character |
| `s = "paper", t = "title"` | `True` | longer mapping |

**Common wrong turn here:** no two-letters-to-one test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the letter mapping for 'paper' and 'title'.
- **At step 5:** the real algorithmic difficulty. Why is one map not enough?
- **At step 7:** an implementation problem. Check both directions before recording.
