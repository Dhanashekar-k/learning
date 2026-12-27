# 297. Serialize and Deserialize Binary Tree: model 7-step loop

[LeetCode 297](https://leetcode.com/problems/serialize-and-deserialize-binary-tree/) · Day 21, coverage set · Tools allowed: Days 1 to 21 (tree traversals, Days 15 to 17).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^4 nodes; values within ±1000 [Likely].
- Any O(n) encoding works; recursion on a path-shaped tree is 10^4 deep, beyond Python's default limit [Certain].

**Common wrong turn here:** storing only one traversal without null markers, which cannot be decoded uniquely.

## 2. Contract
- **Input:** a `Codec` with `serialize(root) → str` and `deserialize(data) → root`.
- **Output:** `deserialize(serialize(t))` must be identical to t (shape and values); the format is your choice [Certain].
- **Edge cases the output must handle:**
  - empty tree;
  - negative values and multi-digit values;
  - path-shaped trees.

**Common wrong turn here:** splitting on characters instead of tokens, which breaks `-12`.

## 3. Brute force
Encode the tree as nested tuples `(val, left, right)` written with `repr`, and decode with a literal parser. Time O(n), space O(n) — not slow, just reliant on Python's parser, which nests too deeply on a 10^4 path [Certain].

**Common wrong turn here:** using `eval` on untrusted data; a literal parser is the safe version.

## 4. Target complexity
O(n) time and space, iterative or with bounded recursion [Certain].

**Common wrong turn here:** aiming for compression; correctness of the round trip is the point.

## 5. Redundancy
> A nested representation repeats brackets and needs a general parser, though a flat preorder token list with a marker for every missing child already determines the tree and decodes with one pointer.

**Common wrong turn here:** "the format is verbose" without naming why a flat marked preorder is enough.

## 6. Tool and invariant
> Preorder with `#` for None, tokens joined by commas; decoding reads tokens left to right, and each call builds exactly the subtree whose encoding starts at the current token, consuming it entirely.

**Common wrong turn here:** forgetting to consume the `#` tokens, so the pointer drifts.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `serialize`: preorder; append `str(val)` or `#`; join with commas.
2. `deserialize`: split on commas; `build()` reads the next token; `#` returns None, else make a node, then `left = build()`, `right = build()`.
3. Return the built root.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 2, 3, None, None, 4, 5]` | `[1, 2, 3, None, None, 4, 5]` | the ordinary case |
| `root = []` | `[]` | empty |
| `root = [1]` | `[1]` | one node |
| `root = [-1000, None, 1000]` | `[-1000, None, 1000]` | negative and multi-digit values |
| `root = [1, 2, None, 3, None, 4]` | `[1, 2, None, 3, None, 4]` | a left path |

**Common wrong turn here:** no empty-tree test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the preorder with `#` markers for the first test.
- **At step 5:** the real algorithmic difficulty here is small: markers make preorder decodable.
- **At step 7:** an implementation problem. One token pointer shared by all calls (or an explicit stack for deep trees).
