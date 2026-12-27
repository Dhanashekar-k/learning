# Implement Min Heap: solutions

[Implement Min Heap (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/min-heap-implementation/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Plain list with a linear minimum search.

**Complexity.** Time O(1) push and O(n) pop or top, space O(n) [Certain].

```python
class MinHeap:
    def __init__(self):
        self.a = []

    def push(self, x: int) -> None:
        self.a.append(x)

    def pop(self) -> int:
        if not self.a:
            return -1
        i = self.a.index(min(self.a))
        return self.a.pop(i)

    def top(self) -> int:
        return min(self.a) if self.a else -1

    def size(self) -> int:
        return len(self.a)
```

## Approach 1: Array binary heap with sift up and sift down
**Idea.** Classic heap on a list. Heaps are taught on Day 18.

**Why it works.** Sift up after a push and sift down after a pop each restore heap order along one path of length O(log n), so the root is always the extreme value [Certain].

**Complexity.** Time O(log n) push and pop, O(1) top and size; space O(n) [Certain].

```python
class MinHeap:
    def __init__(self):
        self.a = []

    def _better(self, x, y):
        return x < y

    def push(self, x: int) -> None:
        a = self.a
        a.append(x)
        i = len(a) - 1
        while i > 0:
            p = (i - 1) // 2
            if self._better(a[i], a[p]):
                a[i], a[p] = a[p], a[i]
                i = p
            else:
                break

    def pop(self) -> int:
        a = self.a
        if not a:
            return -1
        a[0], a[-1] = a[-1], a[0]
        out = a.pop()
        i, n = 0, len(a)
        while True:
            best = i
            for c in (2 * i + 1, 2 * i + 2):
                if c < n and self._better(a[c], a[best]):
                    best = c
            if best == i:
                break
            a[i], a[best] = a[best], a[i]
            i = best
        return out

    def top(self) -> int:
        return self.a[0] if self.a else -1

    def size(self) -> int:
        return len(self.a)
```

## Interview choice
Approach 1 [Likely]; write sift up and sift down as helpers.
