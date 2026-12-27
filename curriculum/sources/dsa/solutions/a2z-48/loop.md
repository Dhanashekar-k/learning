# Union of two sorted arrays: model 7-step loop

[Union of two sorted arrays (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/union-of-two-sorted-arrays-1587115621/1) · Day 4, optional · Tools allowed: Days 1 to 4 (two pointers, Day 4; hash maps, Day 3)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: return the sorted list of distinct values present in a or b; signature `findUnion(self, a, b)` [Unclear].

## 1. Constraints
- 1 ≤ len(a), len(b) ≤ 10^5; both sorted non-decreasing; duplicates possible [Unclear].
- A merge-style scan is O(n + m) [Certain].

**Common wrong turn here:** concatenating and sorting, O((n + m) log(n + m)).

## 2. Contract
- **Input:** sorted lists `a` and `b`.
- **Output:** sorted distinct values of a ∪ b [Certain].
- **Edge cases the output must handle:**
  - duplicates inside one array;
  - one array empty-like (all values in the other);
  - disjoint ranges.

**Common wrong turn here:** keeping duplicates.

## 3. Brute force
sorted(set(a) | set(b)). Time O((n + m) log(n + m)), space O(n + m) [Certain].

**Common wrong turn here:** returning an unsorted set.

## 4. Target complexity
O(n + m) [Certain].

**Common wrong turn here:** nothing faster: every element must be read.

## 5. Redundancy
> Sorting the union re-establishes an order both inputs already have, though a merge with two pointers emits values in order and skips repeats by comparing with the last emitted value.

**Common wrong turn here:** not naming the merge.

## 6. Tool and invariant
> out is the sorted distinct union of a[:i] and b[:j]; take the smaller head, append it unless it equals out[-1].

**Common wrong turn here:** advancing only one pointer on equal heads, which emits the value twice unless the last-value check is there.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. i = j = 0, out = [].
2. Merge, appending the smaller head when it differs from out[-1].
3. Drain the leftovers with the same check.

| Input | Expected | What it catches |
|---|---|---|
| `a = [1, 2, 3, 4, 5], b = [1, 2, 3, 6, 7]` | `[1, 2, 3, 4, 5, 6, 7]` | the ordinary case |
| `a = [2, 2, 3, 4, 5], b = [1, 1, 2, 3, 4]` | `[1, 2, 3, 4, 5]` | duplicates |
| `a = [1, 1, 1], b = [2, 2]` | `[1, 2]` | disjoint |
| `a = [5], b = [5]` | `[5]` | identical |

**Common wrong turn here:** no duplicates test.

## If you got stuck
- **At step 3:** a comprehension gap. Merge the second test by hand.
- **At step 5:** the real algorithmic difficulty. How do you skip duplicates without a set?
- **At step 7:** an implementation problem. Compare with the last emitted value.
