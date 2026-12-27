# Two sum in BST: model 7-step loop

[Two Sum IV - Input is a BST (LeetCode 653, Striver A2Z item)](https://leetcode.com/problems/two-sum-iv-input-is-a-bst/) · Day 17, optional · Tools allowed: Days 1 to 17 (binary search trees, Day 17); two pointers, Day 4

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 to 10^4 nodes; values within ±10^4 [Likely].
- A hash set during traversal is O(n); two BST iterators are O(n) time, O(h) space [Certain].

**Common wrong turn here:** using the same node twice.

## 2. Contract
- **Input:** `root`, `k`.
- **Output:** `True` if two different nodes sum to k [Certain].
- **Edge cases the output must handle:**
  - one node (False);
  - k = 2 · x with only one x;
  - negative values.

**Common wrong turn here:** pairing a node with itself.

## 3. Brute force
Every pair of nodes. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** i ≤ j.

## 4. Target complexity
O(n) time, O(h) space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Checking every pair ignores that inorder is sorted, so a forward iterator and a backward iterator can do the two-pointer scan without materialising the list.

**Common wrong turn here:** not naming the two iterators.

## 6. Tool and invariant
> The forward stack yields values in increasing order, the backward stack in decreasing order; move the side that fixes the sum, stopping when they meet.

**Common wrong turn here:** letting the pointers cross onto the same node.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Forward iterator (left spine) and backward iterator (right spine).
2. Two-pointer loop on their current values.
3. Return True on a hit.

| Input | Expected | What it catches |
|---|---|---|
| `root = [5, 3, 6, 2, 4, None, 7], k = 9` | `True` | the ordinary case |
| `root = [5, 3, 6, 2, 4, None, 7], k = 28` | `False` | absent |
| `root = [1], k = 2` | `False` | one node |
| `root = [2, 1, 3], k = 4` | `True` | uses the root |

**Common wrong turn here:** no 'same node twice' test.

## If you got stuck
- **At step 3:** a comprehension gap. Which pair sums to 9 in the first tree?
- **At step 5:** the real algorithmic difficulty. How do you walk a BST backwards?
- **At step 7:** an implementation problem. Stop when the iterators meet.
