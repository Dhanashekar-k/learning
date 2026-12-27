# Implement stack using Linkedlist: solutions

[Implement stack using Linkedlist (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/implement-stack-using-linkedlist?category=implementation&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Tail insertion with an O(n) pop.

**Complexity.** Time O(1) push and O(n) pop, space O(n) [Certain].

```python
class _N:
    def __init__(self, v, nxt=None):
        self.v, self.next = v, nxt


class LinkedListStack:
    def __init__(self):
        self.head = None

    def push(self, x: int) -> None:
        node = _N(x)
        if self.head is None:
            self.head = node
            return
        cur = self.head
        while cur.next:
            cur = cur.next
        cur.next = node

    def pop(self) -> int:
        if self.head is None:
            return -1
        if self.head.next is None:
            v, self.head = self.head.v, None
            return v
        cur = self.head
        while cur.next.next:
            cur = cur.next
        v, cur.next = cur.next.v, None
        return v

    def top(self) -> int:
        if self.head is None:
            return -1
        cur = self.head
        while cur.next:
            cur = cur.next
        return cur.v

    def isEmpty(self) -> bool:
        return self.head is None

    def size(self) -> int:
        n, cur = 0, self.head
        while cur:
            n, cur = n + 1, cur.next
        return n
```

## Approach 1: Push and pop at the head
**Idea.** The head is the top.

**Why it works.** Inserting before the head and removing the head are both single pointer changes, and they reverse each other in last-in-first-out order [Certain].

**Complexity.** Time O(1) per call, space O(n) [Certain].

```python
class _N:
    def __init__(self, v, nxt=None):
        self.v, self.next = v, nxt


class LinkedListStack:
    def __init__(self):
        self.head = None
        self.n = 0

    def push(self, x: int) -> None:
        self.head = _N(x, self.head)
        self.n += 1

    def pop(self) -> int:
        if self.head is None:
            return -1
        v = self.head.v
        self.head = self.head.next
        self.n -= 1
        return v

    def top(self) -> int:
        return -1 if self.head is None else self.head.v

    def isEmpty(self) -> bool:
        return self.n == 0

    def size(self) -> int:
        return self.n
```

## Interview choice
Approach 1 [Likely].
