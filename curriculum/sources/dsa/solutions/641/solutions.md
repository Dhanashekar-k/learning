# 641. Design Circular Deque: solutions

[LeetCode 641](https://leetcode.com/problems/design-circular-deque/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** A list with a capacity check.

**Complexity.** Time O(k) for front operations, O(1) otherwise; space O(k) [Certain].

```python
class MyCircularDeque:
    def __init__(self, k: int):
        self.k = k
        self.a = []

    def insertFront(self, value: int) -> bool:
        if len(self.a) == self.k:
            return False
        self.a.insert(0, value)
        return True

    def insertLast(self, value: int) -> bool:
        if len(self.a) == self.k:
            return False
        self.a.append(value)
        return True

    def deleteFront(self) -> bool:
        if not self.a:
            return False
        self.a.pop(0)
        return True

    def deleteLast(self) -> bool:
        if not self.a:
            return False
        self.a.pop()
        return True

    def getFront(self) -> int:
        return self.a[0] if self.a else -1

    def getRear(self) -> int:
        return self.a[-1] if self.a else -1

    def isEmpty(self) -> bool:
        return not self.a

    def isFull(self) -> bool:
        return len(self.a) == self.k
```

## Approach 1: Ring buffer with head and size
**Idea.** Fixed array; move the head index instead of the elements. Ring buffers are taught on Day 8.

**Why it works.** Invariant: the deque's elements are a[(head + i) % k] for i in 0..size − 1. Each operation updates head or size so that the invariant holds, and size distinguishes empty from full [Certain].

**Complexity.** Time O(1) per call, space O(k) [Certain].

```python
class MyCircularDeque:
    def __init__(self, k: int):
        self.k = k
        self.a = [0] * k
        self.head = 0
        self.size = 0

    def insertFront(self, value: int) -> bool:
        if self.size == self.k:
            return False
        self.head = (self.head - 1) % self.k
        self.a[self.head] = value
        self.size += 1
        return True

    def insertLast(self, value: int) -> bool:
        if self.size == self.k:
            return False
        self.a[(self.head + self.size) % self.k] = value
        self.size += 1
        return True

    def deleteFront(self) -> bool:
        if not self.size:
            return False
        self.head = (self.head + 1) % self.k
        self.size -= 1
        return True

    def deleteLast(self) -> bool:
        if not self.size:
            return False
        self.size -= 1
        return True

    def getFront(self) -> int:
        return self.a[self.head] if self.size else -1

    def getRear(self) -> int:
        return self.a[(self.head + self.size - 1) % self.k] if self.size else -1

    def isEmpty(self) -> bool:
        return self.size == 0

    def isFull(self) -> bool:
        return self.size == self.k
```

## Interview choice
Approach 1 [Likely]; state the invariant before writing the eight methods.
