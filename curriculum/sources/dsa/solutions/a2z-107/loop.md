# Floor and Ceil in a BST: model 7-step loop

[Floor and Ceil in a BST (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/floor-and-ceil-in-a-bst?category=theory-and-basics&source=strivers-a2z-dsa-sheet) · Day 17, optional · Tools allowed: Days 1 to 17 (binary search trees, Day 17)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `floorCeilOfBST(self, root, key)` returning [floor, ceil], each −1 if missing [Unclear].

## 1. Constraints
- 1 to 10^5 nodes; distinct values [Unclear].
- One root-to-leaf walk per answer, O(h) [Certain].

**Common wrong turn here:** collecting all values and searching them (O(n)).

## 2. Contract
- **Input:** `root`, `key`.
- **Output:** [largest value ≤ key, smallest value ≥ key] [Certain].
- **Edge cases the output must handle:**
  - key present (both equal key);
  - key below all;
  - key above all.

**Common wrong turn here:** strict floor and ceil when the key is present.

## 3. Brute force
Inorder traversal to a sorted list, then scan for the floor and ceil. Time O(n), space O(n) [Certain].

**Common wrong turn here:** scanning an unsorted traversal.

## 4. Target complexity
O(h) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> The full traversal visits nodes that cannot be the floor or ceil, though one walk from the root, remembering the best candidates on each side, finds both.

**Common wrong turn here:** not naming the candidates updated on the walk.

## 6. Tool and invariant
> On the walk, every node with value ≤ key is a floor candidate (keep the latest, which is the largest so far) and every node with value ≥ key is a ceil candidate (keep the latest, the smallest so far).

**Common wrong turn here:** stopping at the first candidate.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. fl = ce = −1; cur = root.
2. If cur.val == key return [key, key]; if smaller, fl = cur.val and go right; else ce = cur.val and go left.
3. Return [fl, ce].

| Input | Expected | What it catches |
|---|---|---|
| `root = [8, 4, 12, 2, 6, 10, 14], key = 11` | `[10, 12]` | the ordinary case |
| `root = [8, 4, 12, 2, 6, 10, 14], key = 8` | `[8, 8]` | present |
| `root = [8, 4, 12], key = 1` | `[-1, 4]` | below all |
| `root = [8, 4, 12], key = 20` | `[12, -1]` | above all |

**Common wrong turn here:** no 'above all' test.

## If you got stuck
- **At step 3:** a comprehension gap. Walk the first tree with key 11.
- **At step 5:** the real algorithmic difficulty. Why is the last floor candidate on the path the best one?
- **At step 7:** an implementation problem. Update the candidate before moving.
