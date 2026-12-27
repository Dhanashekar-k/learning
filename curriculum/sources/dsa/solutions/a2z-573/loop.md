# Heapify Algorithm: model 7-step loop

[Heapify Algorithm (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/heapify-algorithm?category=theory-and-implementation&source=strivers-a2z-dsa-sheet) · Day 18, optional · Tools allowed: Days 1 to 18 (heaps, Day 18)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: nums is a min-heap; set nums[ind] = val and restore the heap in place; signature `heapify(self, nums, ind, val)` [Unclear]. Any valid min-heap with the right values is accepted.

## 1. Constraints
- 1 ≤ n ≤ 10^5 [Unclear].
- One sift up or sift down, O(log n) [Certain].

**Common wrong turn here:** rebuilding the whole heap.

## 2. Contract
- **Input:** min-heap `nums`, index ind, new value val.
- **Output:** nothing; nums is a valid min-heap holding the updated values [Certain].
- **Edge cases the output must handle:**
  - val smaller than the old value (sift up);
  - val larger (sift down);
  - the root or a leaf.

**Common wrong turn here:** sifting in only one direction regardless of the change.

## 3. Brute force
Set the value and sort the whole array (a sorted array is a valid min-heap). Time O(n log n), space O(n) [Certain].

**Common wrong turn here:** sorting descending.

## 4. Target complexity
O(log n) [Certain].

**Common wrong turn here:** O(n) bottom-up rebuild.

## 5. Redundancy
> Sorting reorders every element, though changing one value can only violate heap order on the path between that position and the root (if it decreased) or below it (if it increased).

**Common wrong turn here:** not naming the single path.

## 6. Tool and invariant
> If val < old, swap upward while smaller than the parent; otherwise swap downward with the smaller child while larger than it.

**Common wrong turn here:** swapping with the larger child when sifting down.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. old = nums[ind]; nums[ind] = val.
2. Sift up if val < old, else sift down.
3. Return nothing.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 4, 5, 5, 7, 6], ind = 5, val = 2` | `[1, 4, 2, 5, 7, 5]` | sift up |
| `nums = [2, 4, 3, 7, 5], ind = 0, val = 9` | `[3, 4, 9, 7, 5]` | sift down |
| `nums = [1], ind = 0, val = 5` | `[5]` | one element |
| `nums = [1, 2, 3], ind = 1, val = 2` | `[1, 2, 3]` | no change |

**Common wrong turn here:** no 'no change' test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the tree for the first test and move the 2.
- **At step 5:** the real algorithmic difficulty. Which part of the heap can the change break?
- **At step 7:** an implementation problem. Pick the direction from the comparison with the old value.
