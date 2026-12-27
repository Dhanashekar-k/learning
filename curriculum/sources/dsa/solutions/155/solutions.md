# 155. Min Stack: solutions

[LeetCode 155](https://leetcode.com/problems/min-stack/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** A list; `getMin` scans it.

**Complexity.** Time O(1) for `push`, `pop`, `top`; O(n) for `getMin`. Space O(n) [Certain].

```python
class MinStack:
    def __init__(self):
        self.st = []

    def push(self, val: int) -> None:
        self.st.append(val)

    def pop(self) -> None:
        self.st.pop()

    def top(self) -> int:
        return self.st[-1]

    def getMin(self) -> int:
        return min(self.st)
```

## Approach 1: Each entry stores the minimum below it
**Idea.** Push `(val, min so far)`; the top's second field is the current minimum. Taught on Day 8.

**Why it works.** Invariant: entry i stores the minimum of entries 0..i. The stack below an entry never changes while that entry exists, so the stored value stays correct, and after a pop the new top's stored value is the minimum of what remains [Certain].

**Complexity.** Time O(1) per operation, space O(n) [Certain].

```python
class MinStack:
    def __init__(self):
        self.st = []

    def push(self, val: int) -> None:
        m = val if not self.st else min(val, self.st[-1][1])
        self.st.append((val, m))

    def pop(self) -> None:
        self.st.pop()

    def top(self) -> int:
        return self.st[-1][0]

    def getMin(self) -> int:
        return self.st[-1][1]
```

## Approach 2: A second stack of minimums
**Idea.** Push onto the min stack only when the new value is less than or equal to its top; pop from it only when the popped value equals its top.

**Why it works.** Invariant: the min stack holds, in order, the values that were a (non-strict) new minimum when pushed and are still on the main stack. Using `<=` keeps one copy per duplicate minimum, so popping one copy leaves the other [Certain].

**Complexity.** Time O(1) per operation; space O(n) worst case, less when minimums change rarely [Certain].

```python
class MinStack:
    def __init__(self):
        self.st = []
        self.mins = []

    def push(self, val: int) -> None:
        self.st.append(val)
        if not self.mins or val <= self.mins[-1]:
            self.mins.append(val)

    def pop(self) -> None:
        if self.st.pop() == self.mins[-1]:
            self.mins.pop()

    def top(self) -> int:
        return self.st[-1]

    def getMin(self) -> int:
        return self.mins[-1]
```

## Approach 3: Store differences from the minimum
**Idea.** Keep one `min` value and push `val − min`. A negative stored difference means this push set a new minimum, and it encodes the previous minimum (`old = min − diff`).

**Why it works.** When `val < min`, store `val − min < 0` and set `min = val`; popping a negative difference restores `min = min − diff`. The top value is `min` when the difference is negative, else `min + diff` [Certain].

**Complexity.** Time O(1) per operation; space O(n), one integer per element and no pairs [Certain]. In fixed-width languages the differences can overflow 32 bits (they need 64); Python's integers make that moot.

```python
class MinStack:
    def __init__(self):
        self.st = []
        self.min = None

    def push(self, val: int) -> None:
        if not self.st:
            self.st.append(0)
            self.min = val
        else:
            self.st.append(val - self.min)
            if val < self.min:
                self.min = val

    def pop(self) -> None:
        d = self.st.pop()
        if d < 0:
            self.min -= d
        if not self.st:
            self.min = None

    def top(self) -> int:
        d = self.st[-1]
        return self.min if d < 0 else self.min + d

    def getMin(self) -> int:
        return self.min
```

## Interview choice
Approach 1 [Likely]: the simplest proof and no edge cases. Approach 2 is the common alternative; say why it uses `<=`. Approach 3 is a follow-up answer for "one stack, one extra variable".
