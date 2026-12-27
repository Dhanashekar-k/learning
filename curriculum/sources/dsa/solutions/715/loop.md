# 715. Range Module: model 7-step loop

[LeetCode 715](https://leetcode.com/problems/range-module/) · Day 41, optional · Tools allowed: Days 1 to 41 (Fenwick and segment trees, Day 41); Approach 1 uses ordered boundaries from Day 38

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Coordinates 1 to 10^9, up to 10^4 calls [Likely].
- A sorted boundary list with bisect: O(log k) search plus O(k) slice replacement [Certain].

**Common wrong turn here:** tracking every integer (10^9 cells).

## 2. Contract
- **Input:** addRange, queryRange, removeRange on half-open [left, right).
- **Output:** queryRange's booleans [Certain].
- **Edge cases the output must handle:**
  - touching ranges (merge);
  - removal splitting a range in two;
  - query exactly matching a range.

**Common wrong turn here:** treating ranges as closed.

## 3. Brute force
Track covered unit cells in a set. Time O(right − left) per call, space O(covered cells) [Certain].

**Common wrong turn here:** adding right as a cell.

## 4. Target complexity
O(k) per update worst case, O(log k) per query [Certain].

**Common wrong turn here:** a segment tree over compressed or dynamic coordinates (also fine).

## 5. Redundancy
> Storing cells costs one entry per unit, though coverage is a union of intervals, so storing the sorted boundaries [s0, e0, s1, e1, …] lets each call touch only the boundaries inside its range.

**Common wrong turn here:** not naming the boundary list.

## 6. Tool and invariant
> iv is sorted and alternates start, end; a point x is covered iff bisect_right(iv, x) is odd; add and remove replace the boundaries inside [left, right] with at most two new ones chosen by parity.

**Common wrong turn here:** mixing bisect_left and bisect_right (touching ranges must merge on add and stay split correctly on remove).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. add: i = bisect_left(iv, left), j = bisect_right(iv, right); keep left if i even, right if j even; replace iv[i:j].
2. remove: same indices; keep left if i odd, right if j odd.
3. query: i = bisect_right(iv, left), j = bisect_left(iv, right); covered iff i == j and i odd.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["RangeModule", "addRange", "removeRange", "queryRange", "queryRange", "queryRange"], args = [[], [10, 20], [14, 16], [10, 14], [13, 15], [16, 17]]` | `[None, None, None, True, False, True]` | the ordinary case |
| `ops = ["RangeModule", "addRange", "addRange", "queryRange"], args = [[], [1, 3], [3, 5], [1, 5]]` | `[None, None, None, True]` | touching ranges merge |
| `ops = ["RangeModule", "queryRange"], args = [[], [1, 2]]` | `[None, False]` | empty |
| `ops = ["RangeModule", "addRange", "removeRange", "queryRange", "queryRange"], args = [[], [1, 10], [1, 10], [1, 2], [5, 6]]` | `[None, None, None, False, False]` | remove everything |

**Common wrong turn here:** no touching-ranges test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the boundary list after each call of the first test.
- **At step 5:** the real algorithmic difficulty. What does the parity of a bisect index tell you?
- **At step 7:** an implementation problem. Use bisect_left for left and bisect_right for right in updates.
