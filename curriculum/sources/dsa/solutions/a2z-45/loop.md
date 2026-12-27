# Intersection of two sorted arrays: model 7-step loop

[Intersection of two sorted arrays (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/intersection-of-two-sorted-array-1587115620/1) · Day 4, optional · Tools allowed: Days 1 to 4 (two pointers, Day 4; hash maps, Day 3)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: return the sorted distinct values present in both a and b; signature `intersection(self, a, b)` [Unclear]. Striver's article also shows a version that keeps repeated common values as many times as both contain; the same two-pointer loop does that without the last-value check.

## 1. Constraints
- 1 ≤ len(a), len(b) ≤ 10^5; both sorted [Unclear].
- A two-pointer scan is O(n + m) [Certain].

**Common wrong turn here:** nested loops, O(n · m).

## 2. Contract
- **Input:** sorted lists `a` and `b`.
- **Output:** sorted distinct common values [Certain].
- **Edge cases the output must handle:**
  - no common values ([]);
  - duplicates in both;
  - one array inside the other.

**Common wrong turn here:** emitting a repeated common value several times.

## 3. Brute force
For each distinct value of a, scan b for it. Time O(n · m), space O(n) [Certain].

**Common wrong turn here:** returning values in b's order with duplicates.

## 4. Target complexity
O(n + m) [Certain].

**Common wrong turn here:** binary search per element (O(n log m), fine but not optimal for similar sizes).

## 5. Redundancy
> Scanning b for every value of a repeats work, though both are sorted, so advancing the pointer at the smaller head finds every common value in one pass.

**Common wrong turn here:** not naming the pointer that advances.

## 6. Tool and invariant
> All common values below min(a[i], b[j]) are already emitted; if heads differ, the smaller one cannot match anything later in the other array, so advance it.

**Common wrong turn here:** advancing both pointers when the heads differ.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. i = j = 0.
2. Equal heads: emit (unless equal to the last emitted) and advance both; else advance the smaller.
3. Stop when either runs out.

| Input | Expected | What it catches |
|---|---|---|
| `a = [1, 2, 2, 3, 4], b = [2, 2, 4, 6]` | `[2, 4]` | the ordinary case |
| `a = [1, 2], b = [3, 4]` | `[]` | none |
| `a = [1, 1, 1], b = [1, 1]` | `[1]` | duplicates |
| `a = [2, 3, 4], b = [1, 2, 3, 4, 5]` | `[2, 3, 4]` | contained |

**Common wrong turn here:** no 'none in common' test.

## If you got stuck
- **At step 3:** a comprehension gap. Walk the first test with two fingers.
- **At step 5:** the real algorithmic difficulty. Why can the smaller head be discarded?
- **At step 7:** an implementation problem. Deduplicate against the last emitted value.
