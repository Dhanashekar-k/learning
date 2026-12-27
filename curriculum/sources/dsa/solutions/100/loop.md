# 100. Same Tree: model 7-step loop

[LeetCode 100](https://leetcode.com/problems/same-tree/) · Day 15, core · Tools allowed: Days 1 to 15 (recursion, Day 15).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Each tree has up to 100 nodes; values within ±10^4 [Likely].
- Size is tiny; the question tests simultaneous recursion on two structures [Certain].

**Common wrong turn here:** comparing only the in-order sequences, which ignores shape.

## 2. Contract
- **Input:** roots `p` and `q`.
- **Output:** `True` exactly when the trees have the same shape and the same value at every position [Certain].
- **Edge cases the output must handle:**
  - both empty;
  - one empty;
  - same values in mirrored positions;
  - same value set, different shape.

**Common wrong turn here:** returning `True` when one tree is a prefix of the other's traversal.

## 3. Brute force
Serialise both trees with explicit markers for missing children and compare the lists. Time O(n + m), space O(n + m) [Certain].

**Common wrong turn here:** serialising without missing-child markers, so different shapes give the same list.

## 4. Target complexity
O(min(n, m)) with early exit [Certain].

**Common wrong turn here:** building both serialisations fully even when the roots already differ.

## 5. Redundancy
> Serialising builds whole copies of both trees, though two trees are equal exactly when their roots match and both pairs of subtrees are equal, which can be checked in place and stops at the first difference.

**Common wrong turn here:** "copies cost memory" without the recursive definition of equality.

## 6. Tool and invariant
> `same(p, q)`: if both are None, True; if exactly one is None or the values differ, False; otherwise `same(p.left, q.left) and same(p.right, q.right)`.

**Common wrong turn here:** checking `p.val == q.val` before checking for None.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Both None: return True.
2. One None or values differ: return False.
3. Return the conjunction of the two recursive calls.

| Input | Expected | What it catches |
|---|---|---|
| `p = [1, 2, 3], q = [1, 2, 3]` | `True` | equal trees |
| `p = [1, 2], q = [1, None, 2]` | `False` | same values, different shape |
| `p = [1, 2, 1], q = [1, 1, 2]` | `False` | mirrored values |
| `p = [], q = []` | `True` | both empty |
| `p = [1], q = []` | `False` | one empty |
| `p = [1, None, 2], q = [1, None, 2]` | `True` | equal with a missing child |

**Common wrong turn here:** not testing an empty tree against a non-empty one.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the second test's two trees.
- **At step 5:** the real algorithmic difficulty here is small: define "equal" recursively.
- **At step 7:** an implementation problem. Handle the None cases before reading `.val`.
