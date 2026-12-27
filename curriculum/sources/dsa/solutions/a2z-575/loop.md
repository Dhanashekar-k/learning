# Implement Max Heap: model 7-step loop

[Implement Max Heap (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/max-heap-implementation/1) · Day 18, optional · Tools allowed: Days 1 to 18 (heaps, Day 18)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Interface chosen here: class `MaxHeap` with `push(x)`, `pop()` (removes and returns the maximum, −1 if empty), `top()` (−1 if empty) and `size()`, on an array without heapq [Unclear].

## 1. Constraints
- Up to 10^5 operations [Unclear].
- A binary heap gives O(log n) push and pop, O(1) top [Certain].

**Common wrong turn here:** keeping the array sorted, which makes push O(n).

## 2. Contract
- **Input:** a sequence of operations.
- **Output:** the maximum on top and pop, −1 when empty [Certain].
- **Edge cases the output must handle:**
  - pop on empty;
  - duplicates;
  - alternating push and pop.

**Common wrong turn here:** returning None on an empty pop.

## 3. Brute force
A plain list scanned for the maximum on every pop and top. Time O(n) per pop or top, O(1) per push [Certain].

**Common wrong turn here:** removing by value when duplicates exist (remove the found index).

## 4. Target complexity
O(log n) push and pop, O(1) top [Certain].

**Common wrong turn here:** nothing faster for comparison-based heaps.

## 5. Redundancy
> Scanning for the maximum rereads every element, though a binary heap keeps the maximum at index 0 and repairs order along one root-to-leaf path per operation.

**Common wrong turn here:** not naming the heap order and the single repair path.

## 6. Tool and invariant
> Heap order: a[parent] >= a[child] for every child at 2i + 1 and 2i + 2; push appends and sifts up, pop moves the last element to the root and sifts down.

**Common wrong turn here:** sifting down toward the wrong child (it must be the better of the two children).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Array a.
2. push: append, sift up; pop: swap root with last, remove, sift down.
3. top reads a[0].

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["MaxHeap", "push", "push", "push", "top", "pop", "pop", "size"], args = [[], [5], [1], [3], [], [], [], []]` | `[None, None, None, None, 5, 5, 3, 1]` | the ordinary case |
| `ops = ["MaxHeap", "pop", "top", "size"], args = [[], [], [], []]` | `[None, -1, -1, 0]` | empty |
| `ops = ["MaxHeap", "push", "push", "pop", "pop"], args = [[], [2], [2], [], []]` | `[None, None, None, 2, 2]` | duplicates |
| `ops = ["MaxHeap", "push", "pop", "push", "top"], args = [[], [7], [], [4], []]` | `[None, None, 7, None, 4]` | reuse after empty |

**Common wrong turn here:** no duplicates test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the heap array after each push in the first test.
- **At step 5:** the real algorithmic difficulty. Which elements can a single push or pop disturb?
- **At step 7:** an implementation problem. Pick the better child when sifting down.
