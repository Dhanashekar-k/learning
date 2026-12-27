# Implement queue using Linkedlist: solutions

[Implement queue using Linkedlist (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/implement-queue-using-linkedlist?category=implementation&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** No tail pointer; push walks the list.

**Complexity.** Time O(n) push and O(1) pop, space O(n) [Certain].

```python
class _N:
    def __init__(self, v):
        self.v, self.next = v, None


class LinkedListQueue:
    def __init__(self):
        self.head = None

    def push(self, x: int) -> None:
        if self.head is None:
            self.head = _N(x)
            return
        cur = self.head
        while cur.next:
            cur = cur.next
        cur.next = _N(x)

    def pop(self) -> int:
        if self.head is None:
            return -1
        v, self.head = self.head.v, self.head.next
        return v

    def peek(self) -> int:
        return -1 if self.head is None else self.head.v

    def isEmpty(self) -> bool:
        return self.head is None

    def size(self) -> int:
        n, cur = 0, self.head
        while cur:
            n, cur = n + 1, cur.next
        return n
```

## Approach 1: Head and tail pointers
**Idea.** Insert after tail, remove at head.

**Why it works.** Both ends are reachable in O(1); the tail reset keeps the empty state consistent [Certain].

**Complexity.** Time O(1) per call, space O(n) [Certain].

```python
class _N:
    def __init__(self, v):
        self.v, self.next = v, None


class LinkedListQueue:
    def __init__(self):
        self.head = self.tail = None
        self.n = 0

    def push(self, x: int) -> None:
        node = _N(x)
        if self.tail is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.n += 1

    def pop(self) -> int:
        if self.head is None:
            return -1
        v = self.head.v
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        self.n -= 1
        return v

    def peek(self) -> int:
        return -1 if self.head is None else self.head.v

    def isEmpty(self) -> bool:
        return self.n == 0

    def size(self) -> int:
        return self.n
```

## Interview choice
Approach 1 [Likely].
