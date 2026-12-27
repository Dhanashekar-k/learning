# Implement Queue using Stack: solutions

[Implement Queue using Stacks (LeetCode 232, Striver A2Z item)](https://leetcode.com/problems/implement-queue-using-stacks/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Transfer there and back on every pop or peek.

**Complexity.** Time O(n) per pop and peek, space O(n) [Certain].

```python
class MyQueue:
    def __init__(self):
        self.a = []

    def push(self, x: int) -> None:
        self.a.append(x)

    def _front(self, remove):
        b = []
        while self.a:
            b.append(self.a.pop())
        x = b.pop() if remove else b[-1]
        while b:
            self.a.append(b.pop())
        return x

    def pop(self) -> int:
        return self._front(True)

    def peek(self) -> int:
        return self._front(False)

    def empty(self) -> bool:
        return not self.a
```

## Approach 1: Input and output stacks, lazy transfer
**Idea.** Reverse into the output stack only when it is empty. Taught on Day 8.

**Why it works.** Elements in out are older than all elements in inp, and out's top is the oldest of them, so out's top is the queue front whenever out is non-empty. Each element is moved at most once, so the total work over m calls is O(m) [Certain].

**Complexity.** Time O(1) amortised per call, space O(n) [Certain].

```python
class MyQueue:
    def __init__(self):
        self.inp, self.out = [], []

    def push(self, x: int) -> None:
        self.inp.append(x)

    def _fill(self):
        if not self.out:
            while self.inp:
                self.out.append(self.inp.pop())

    def pop(self) -> int:
        self._fill()
        return self.out.pop()

    def peek(self) -> int:
        self._fill()
        return self.out[-1]

    def empty(self) -> bool:
        return not self.inp and not self.out
```

## Interview choice
Approach 1 [Likely]; explain the amortised argument.
