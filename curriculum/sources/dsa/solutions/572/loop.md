# 572. Subtree of Another Tree: model 7-step loop

[LeetCode 572](https://leetcode.com/problems/subtree-of-another-tree/) · Day 21, coverage set · Tools allowed: Days 1 to 21 (tree DFS, Days 15 to 17; hashing, Day 3).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 2000 nodes in `root` and 1000 in `subRoot`; values within ±10^4 [Likely].
- Comparing `subRoot` at every node is O(m·n) = 2·10^6 in the worst case: passes. O(m + n) exists with serialisation or subtree hashing [Certain].

**Common wrong turn here:** matching only values or only shape, not both.

## 2. Contract
- **Input:** `root` and `subRoot`.
- **Output:** `True` if some node of root, together with all its descendants, is identical to subRoot [Certain].
- **Edge cases the output must handle:**
  - a matching node whose subtree has extra descendants (not a match);
  - values that are substrings of each other (12 versus 2) when serialising;
  - subRoot equal to the whole tree.

**Common wrong turn here:** accepting a prefix of a subtree as a match.

## 3. Brute force
For every node of root, serialise its entire subtree and compare with subRoot's serialisation. Time O(m·n), space O(m·n) for the strings [Certain].

**Common wrong turn here:** serialising without null markers, so different shapes look the same.

## 4. Target complexity
O(m + n) [Certain].

**Common wrong turn here:** assuming the O(m·n) same-tree check is too slow; at these sizes it passes, but say what would scale.

## 5. Redundancy
> Re-serialising or re-comparing every subtree repeats work on shared descendants, though each subtree's shape-and-values can be given one identifier computed bottom-up from its children's identifiers, so equality becomes an integer comparison.

**Common wrong turn here:** "comparisons repeat" without the bottom-up identifier.

## 6. Tool and invariant
> Assign each distinct `(value, left id, right id)` triple an integer id (shared dictionary, empty subtree id 0); two subtrees are identical exactly when their ids are equal, so compute subRoot's id and look for it among root's node ids.

**Common wrong turn here:** using Python's `hash` of the triple as the identifier, which can collide; interning in a dictionary cannot.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `ids = {}`; `sig(node)` returns 0 for None, else `ids.setdefault((val, sig(left), sig(right)), len(ids) + 1)`.
2. Compute `target = sig(subRoot)`.
3. Return whether any node of root has `sig == target` (collect during the same traversal).

| Input | Expected | What it catches |
|---|---|---|
| `root = [3, 4, 5, 1, 2], subRoot = [4, 1, 2]` | `True` | the ordinary match |
| `root = [3, 4, 5, 1, 2, None, None, None, None, 0], subRoot = [4, 1, 2]` | `False` | extra descendants |
| `root = [1, 1], subRoot = [1]` | `True` | a leaf match |
| `root = [12], subRoot = [2]` | `False` | serialisation pitfall |
| `root = [1, 2, 3], subRoot = [1, 2]` | `False` | a prefix is not a subtree |

**Common wrong turn here:** no test with extra descendants below the matching node.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the second test and see why 4's subtree differs.
- **At step 5:** the real algorithmic difficulty. Give equal subtrees equal names, bottom-up.
- **At step 7:** an implementation problem. Intern triples in a dictionary; empty child is id 0.
