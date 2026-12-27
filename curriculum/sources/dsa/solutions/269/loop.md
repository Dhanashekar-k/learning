# 269. Alien Dictionary: model 7-step loop

[LeetCode 269](https://leetcode.com/problems/alien-dictionary/) (Premium) · Day 28, coverage set · Tools allowed: Days 1 to 28 (topological sort, Day 24).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 100 words of up to 100 lowercase letters, sorted in the alien order [Likely].
- At most 26 letters, so the graph has at most 26 nodes; deriving edges from adjacent word pairs is O(total characters) [Certain].

**Common wrong turn here:** deriving constraints from all pairs of words, or from every position instead of only the first difference.

## 2. Contract
- **Input:** `words`, sorted lexicographically by unknown letter order.
- **Output:** a string containing every letter that appears, in an order consistent with the list; any valid order is accepted; `""` if no order is consistent [Certain].
- **Edge cases the output must handle:**
  - a longer word before its own prefix (`"abc"` before `"ab"`: invalid);
  - contradictory constraints (a cycle);
  - letters with no constraints (must still appear);
  - a single word.

**Common wrong turn here:** omitting letters that never appear in a constraint.

## 3. Brute force
Try every permutation of the distinct letters; return the first under which the words are sorted, or `""`. Time O(k!·total length) for k letters, space O(k) [Certain].

**Common wrong turn here:** checking only adjacent letters inside words.

## 4. Target complexity
O(total characters + 26^2) [Certain].

**Common wrong turn here:** comparing every pair of words (O(n^2·L)).

## 5. Redundancy
> Testing whole permutations ignores that each adjacent pair of words gives at most one fact (their first differing letters), and these facts are exactly the edges of a graph whose topological orders are the answers.

**Common wrong turn here:** "permutations are many" without extracting edges.

## 6. Tool and invariant
> For each adjacent pair, the first differing letters give an edge `a → b` (and a longer word before its own prefix makes the input invalid); Kahn's algorithm over all letters outputs a valid order exactly when the graph is acyclic.

**Common wrong turn here:** adding duplicate edges and double-counting in-degrees.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Every letter gets a node; for each adjacent pair, add the first-difference edge once (or return `""` on the prefix violation).
2. Kahn's algorithm.
3. Return the order if it has every letter, else `""`.

| Input | Expected | What it catches |
|---|---|---|
| `words = ["wrt", "wrf", "er", "ett", "rftt"]` | `"wertf"` | the ordinary case |
| `words = ["z", "x"]` | `"zx"` | one edge |
| `words = ["z", "x", "z"]` | `""` | a cycle |
| `words = ["abc", "ab"]` | `""` | prefix violation |
| `words = ["a"]` | `"a"` | a single word |

**Common wrong turn here:** expecting one exact order; the checker accepts any valid one.

## If you got stuck
- **At step 3:** a comprehension gap. For the first test, write the fact each adjacent pair gives.
- **At step 5:** the real algorithmic difficulty. Only the first difference of adjacent words carries information; the rest is a topological sort.
- **At step 7:** an implementation problem. Include unconstrained letters; detect the prefix case.
