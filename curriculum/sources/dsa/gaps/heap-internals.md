# Coverage lesson: inside a heap

*New (Dec 2026). Covers Striver A2Z step 14, "Theory and implementation": heapify, build heap, min and max heap, checking a heap, converting min to max, heap sort. Attempt each "Before you read" box first.*

`heapq` does all of this for you. Interviews ask you to build it because the cost claims (O(log n) push, O(n) build) only make sense once you know the layout.

## 1. The layout and the invariant

A binary heap is a complete binary tree stored in an array: the children of index i are `2i + 1` and `2i + 2`, its parent is `(i - 1) // 2`. Completeness is what makes the array dense, and it keeps the height at floor(log2 n).

**Min-heap invariant:** every element is at most each of its children (so the minimum is at index 0). Nothing is said about siblings or cousins: a heap is not sorted.

> **Before you read.** After you append a new element at the end, which single path can violate the invariant? After you replace the root with the last element, which path?

## 2. Sift up and sift down

```python
def sift_up(h, i):
    while i > 0:
        p = (i - 1) // 2
        if h[p] <= h[i]:
            break
        h[p], h[i] = h[i], h[p]
        i = p

def sift_down(h, i, n=None):
    n = len(h) if n is None else n
    while True:
        l, r, m = 2 * i + 1, 2 * i + 2, i
        if l < n and h[l] < h[m]: m = l
        if r < n and h[r] < h[m]: m = r
        if m == i:
            return
        h[i], h[m] = h[m], h[i]
        i = m

def push(h, x):
    h.append(x)
    sift_up(h, len(h) - 1)

def pop(h):
    last = h.pop()
    if not h:
        return last
    top, h[0] = h[0], last
    sift_down(h, 0)
    return top
```

Push only disturbs the path from the new leaf up to the root; pop only the path from the root down. Each path has O(log n) nodes, hence O(log n).

## 3. Building a heap in O(n)

> **Before you read.** n pushes cost O(n log n). Sifting down every non-leaf, from the last one back to the root, also builds a heap. Why is that only O(n)?

```python
def heapify(h):
    for i in range(len(h) // 2 - 1, -1, -1):
        sift_down(h, i)
```

**Why it is correct:** when you sift down node i, both of its subtrees are already heaps (they were processed earlier, or are leaves), and sift down turns "two heaps under a possibly wrong root" into one heap.

**Why it is O(n):** a node at height h costs O(h). About n/2 nodes have height 0, n/4 height 1, n/8 height 2, and so on, so the total is n * (0/2 + 1/4 + 2/8 + 3/16 + ...) = O(n), because that series converges (to 1). Most nodes are near the bottom, where sifting down is cheap. Pushing one by one is O(n log n) because most nodes are added near the bottom and may sift up the whole height.

## 4. Heap sort

Build a max-heap, then repeatedly swap the root (the maximum) with the last element of the heap region, shrink the region by one, and sift the new root down.

```python
def heap_sort(a):
    def down(i, n):                       # max-heap sift down within a[:n]
        while True:
            l, r, m = 2 * i + 1, 2 * i + 2, i
            if l < n and a[l] > a[m]: m = l
            if r < n and a[r] > a[m]: m = r
            if m == i:
                return
            a[i], a[m] = a[m], a[i]
            i = m
    n = len(a)
    for i in range(n // 2 - 1, -1, -1):
        down(i, n)
    for end in range(n - 1, 0, -1):
        a[0], a[end] = a[end], a[0]
        down(0, end)
    return a
```

O(n log n) in every case, O(1) extra space, not stable. In practice it is slower than quicksort or Timsort because it jumps around memory.

## 5. Small questions from the sheet

- **Is this array a min-heap?** Check `a[(i - 1) // 2] <= a[i]` for every i >= 1. O(n).
- **Convert a min-heap to a max-heap:** the existing order does not help; run max-heapify on the array, O(n).
- **K-th largest element:** a min-heap of size k (O(n log k)), or quickselect (average O(n), see the Day 15 coverage lesson).
- **Max-heap with heapq:** push negated values (or tuples with a negated key), and negate again when you pop.

## Traps

- Assuming a heap is sorted: the second smallest is `h[1]` or `h[2]`, but nothing else beyond the root is in any order.
- Building with n pushes and then claiming O(n): that is `heapify`, not repeated `heappush`.
- Off-by-one in the children of a 1-based heap (`2i` and `2i + 1`) versus a 0-based heap (`2i + 1` and `2i + 2`).

## Practice

Today's Striver A2Z bank (heapify, build heap, min and max heap, check a heap, convert min to max, heap sort, k-th largest). Write `push`, `pop` and `heapify` from a blank editor and test them against `heapq` on random arrays.
