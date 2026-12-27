# Kth element of 2 sorted arrays: model 7-step loop

[Kth element of 2 sorted arrays (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/kth-element-of-2-sorted-arrays?category=faqs&source=strivers-a2z-dsa-sheet) · Day 11, optional · Tools allowed: Days 1 to 11 (binary search on the answer, Day 11)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: return the k-th smallest (1-based) element of the merged arrays; signature `kthElement(self, a, b, k)` [Unclear].

## 1. Constraints
- 1 ≤ len(a), len(b) ≤ 10^6; 1 ≤ k ≤ len(a) + len(b) [Unclear].
- Merging up to k is O(k); a partition binary search is O(log min(n, m)) [Certain].

**Common wrong turn here:** concatenating and sorting.

## 2. Contract
- **Input:** sorted `a`, `b`, k.
- **Output:** the k-th smallest of all elements [Certain].
- **Edge cases the output must handle:**
  - k = 1;
  - k = n + m;
  - all of a smaller than b.

**Common wrong turn here:** 0-based k.

## 3. Brute force
Merge with two pointers until k elements are taken. Time O(k), space O(1) [Certain].

**Common wrong turn here:** merging everything when only k are needed.

## 4. Target complexity
O(log min(n, m)) [Certain].

**Common wrong turn here:** binary search on the value range (works, O(log V · log n)).

## 5. Redundancy
> The merge visits k elements, though the answer is fixed by how many of the first k come from a, a number that can be binary searched by comparing the four elements around the cut.

**Common wrong turn here:** not naming the partition count.

## 6. Tool and invariant
> Take i from a and k − i from b; the cut is valid when a[i − 1] ≤ b[k − i] and b[k − i − 1] ≤ a[i] (with ±∞ outside); then the answer is max(a[i − 1], b[k − i − 1]).

**Common wrong turn here:** searching i over [0, len(a)] without clamping to [max(0, k − m), min(k, n)].

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Make a the shorter array.
2. Binary search i in [max(0, k − m), min(k, n)] using the cut conditions.
3. Return the larger left neighbour.

| Input | Expected | What it catches |
|---|---|---|
| `a = [2, 3, 6, 7, 9], b = [1, 4, 8, 10], k = 5` | `6` | the ordinary case |
| `a = [100, 112, 256, 349, 770], b = [72, 86, 113, 119, 265, 445, 892], k = 7` | `256` | longer |
| `a = [1], b = [2], k = 1` | `1` | k = 1 |
| `a = [1, 2], b = [3, 4], k = 4` | `4` | k = n + m |

**Common wrong turn here:** no k = n + m test.

## If you got stuck
- **At step 3:** a comprehension gap. Merge the first test up to five elements.
- **At step 5:** the real algorithmic difficulty. What decides how many of the first k come from a?
- **At step 7:** an implementation problem. Clamp the search range for i.
