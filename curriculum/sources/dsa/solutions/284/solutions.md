# 284. Peeking Iterator: solutions

[LeetCode 284](https://leetcode.com/problems/peeking-iterator/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The checker wraps each list in a minimal Iterator class with next() and hasNext().

## Brute force
**Idea.** Drain into a list.

**Complexity.** Time O(1) per call, O(n) setup and space [Certain].

```python
class PeekingIterator:
    def __init__(self, iterator):
        self.items = []
        while iterator.hasNext():
            self.items.append(iterator.next())
        self.i = 0

    def peek(self):
        return self.items[self.i]

    def next(self):
        self.i += 1
        return self.items[self.i - 1]

    def hasNext(self):
        return self.i < len(self.items)
```

## Approach 1: One-element cache
**Idea.** Prefetch exactly one element. Design composition is taught on Day 45.

**Why it works.** The cache always holds the element the next call to next would return, so peek can return it without consuming the underlying iterator again [Certain].

**Complexity.** Time O(1) per call, space O(1) [Certain].

```python
class PeekingIterator:
    def __init__(self, iterator):
        self.it = iterator
        self.has = iterator.hasNext()
        self.cache = iterator.next() if self.has else None

    def peek(self):
        return self.cache

    def next(self):
        val = self.cache
        self.has = self.it.hasNext()
        self.cache = self.it.next() if self.has else None
        return val

    def hasNext(self):
        return self.has
```

## Interview choice
Approach 1 [Likely].
