# 341. Flatten Nested List Iterator: solutions

[LeetCode 341](https://leetcode.com/problems/flatten-nested-list-iterator/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The checker builds NestedInteger objects from nested Python lists.

## Brute force
**Idea.** Flatten eagerly.

**Complexity.** Time O(total size), space O(total size) [Certain].

```python
class NestedIterator:
    def __init__(self, nestedList):
        self.vals = []
        stack = [iter(nestedList)]
        while stack:
            x = next(stack[-1], None)
            if x is None:
                stack.pop()
            elif x.isInteger():
                self.vals.append(x.getInteger())
            else:
                stack.append(iter(x.getList()))
        self.i = 0

    def next(self) -> int:
        self.i += 1
        return self.vals[self.i - 1]

    def hasNext(self) -> bool:
        return self.i < len(self.vals)
```

## Approach 1: Lazy stack of frames
**Idea.** Descend only when hasNext needs to. Design composition is taught on Day 45.

**Why it works.** hasNext moves the frames forward until the top points at an integer or the stack empties, so each element is visited once overall, giving amortised O(1) [Certain].

**Complexity.** Time amortised O(1) per call, space O(depth) [Certain].

```python
class NestedIterator:
    def __init__(self, nestedList):
        self.stack = [[nestedList, 0]]

    def _advance(self):
        while self.stack:
            lst, i = self.stack[-1]
            if i == len(lst):
                self.stack.pop()
                continue
            x = lst[i]
            if x.isInteger():
                return True
            self.stack[-1][1] += 1
            self.stack.append([x.getList(), 0])
        return False

    def next(self) -> int:
        self._advance()
        lst, i = self.stack[-1]
        self.stack[-1][1] += 1
        return lst[i].getInteger()

    def hasNext(self) -> bool:
        return self._advance()
```

## Interview choice
Approach 1 [Likely].
