# Implement Stack using Queue: solutions

[Implement Stack using Queues (LeetCode 225, Striver A2Z item)](https://leetcode.com/problems/implement-stack-using-queues/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Two queues, move n − 1 elements on pop and top.

**Complexity.** Time O(1) push and O(n) pop/top, space O(n) [Certain].

```python
from collections import deque

class MyStack:
    def __init__(self):
        self.q = deque()

    def push(self, x: int) -> None:
        self.q.append(x)

    def _last(self, remove):
        other = deque()
        while len(self.q) > 1:
            other.append(self.q.popleft())
        x = self.q.popleft()
        if not remove:
            other.append(x)
        self.q = other
        return x

    def pop(self) -> int:
        return self._last(True)

    def top(self) -> int:
        return self._last(False)

    def empty(self) -> bool:
        return not self.q
```

## Approach 1: One queue rotated on push
**Idea.** Keep the newest element at the front.

**Why it works.** After appending x, moving the previous n elements from front to back puts x first and keeps the older elements in their stack order behind it [Certain].

**Complexity.** Time O(n) push, O(1) pop, top and empty; space O(n) [Certain].

```python
from collections import deque

class MyStack:
    def __init__(self):
        self.q = deque()

    def push(self, x: int) -> None:
        self.q.append(x)
        for _ in range(len(self.q) - 1):
            self.q.append(self.q.popleft())

    def pop(self) -> int:
        return self.q.popleft()

    def top(self) -> int:
        return self.q[0]

    def empty(self) -> bool:
        return not self.q
```

## Interview choice
Approach 1 [Likely]; say which operation is O(n) and why.
