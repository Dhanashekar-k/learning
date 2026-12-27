# Requirements needed to construct a unique BT: model 7-step loop

[Requirements needed to construct a unique BT (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/requirements-needed-to-construct-a-unique-bt?category=construction-problems&source=strivers-a2z-dsa-sheet) · Day 16, optional · Tools allowed: Days 1 to 16 (tree depth-first search, Day 16)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: traversal types are coded 1 = preorder, 2 = inorder, 3 = postorder; return True if a binary tree with distinct values is uniquely determined by traversals of types a and b; signature `uniqueBinaryTree(self, a, b)` [Unclear].

## 1. Constraints
- a, b ∈ {1, 2, 3} [Unclear].
- O(1) [Certain].

**Common wrong turn here:** accepting preorder plus postorder.

## 2. Contract
- **Input:** two traversal codes a and b.
- **Output:** `True` exactly when one of them is inorder and the other is preorder or postorder [Certain].
- **Edge cases the output must handle:**
  - the same traversal twice (False);
  - preorder with postorder (False);
  - inorder with preorder (True).

**Common wrong turn here:** returning True for inorder with inorder.

## 3. Brute force
Enumerate all binary tree shapes with up to 4 distinct labels and test whether the pair of traversal functions is injective. Time constant (a few hundred trees), space constant [Certain].

**Common wrong turn here:** testing only with 2 nodes, where preorder plus postorder looks unique for some shapes but not all.

## 4. Target complexity
O(1) [Certain].

**Common wrong turn here:** nothing to improve.

## 5. Redundancy
> Testing injectivity by enumeration rediscovers a known fact each time, though the rule is fixed: inorder separates the left and right subtrees, and preorder or postorder identifies the root; without inorder, a single child's side is ambiguous.

**Common wrong turn here:** not stating why inorder is necessary.

## 6. Tool and invariant
> Unique exactly when {a, b} = {2, 1} or {2, 3}.

**Common wrong turn here:** treating the order of a and b as significant.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Return a != b and 2 in (a, b).
2. (That covers both valid pairs.)
3. Explain the counterexample for 1 and 3.

| Input | Expected | What it catches |
|---|---|---|
| `a = 1, b = 2` | `True` | preorder and inorder |
| `a = 3, b = 2` | `True` | postorder and inorder |
| `a = 1, b = 3` | `False` | preorder and postorder |
| `a = 2, b = 2` | `False` | same traversal |

**Common wrong turn here:** no same-traversal test.

## If you got stuck
- **At step 3:** a comprehension gap. Find two trees with the same preorder and postorder.
- **At step 5:** the real algorithmic difficulty. What does inorder tell you that the others do not?
- **At step 7:** an implementation problem. a != b and one of them is 2.
