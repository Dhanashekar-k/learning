# 1472. Design Browser History: solutions

[LeetCode 1472](https://leetcode.com/problems/design-browser-history/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** A list and an index; slice off the forward pages on each visit.

**Complexity.** Time O(n) per visit, O(1) per back/forward; space O(n) [Certain].

```python
class BrowserHistory:
    def __init__(self, homepage: str):
        self.pages, self.cur = [homepage], 0

    def visit(self, url: str) -> None:
        self.pages = self.pages[:self.cur + 1] + [url]
        self.cur += 1

    def back(self, steps: int) -> str:
        self.cur = max(0, self.cur - steps)
        return self.pages[self.cur]

    def forward(self, steps: int) -> str:
        self.cur = min(len(self.pages) - 1, self.cur + steps)
        return self.pages[self.cur]
```

## Approach 1: Array with a logical end
**Idea.** Overwrite in place and track the last valid index. Arrays are taught on Day 2.

**Why it works.** Invariant: `pages[0..last]` is the reachable history and `0 ≤ cur ≤ last`. Visiting writes at `cur + 1` and makes it the new end, discarding forward pages logically [Certain].

**Complexity.** Time O(1) amortised per call, space O(n) [Certain].

```python
class BrowserHistory:
    def __init__(self, homepage: str):
        self.pages, self.cur, self.last = [homepage], 0, 0

    def visit(self, url: str) -> None:
        self.cur += 1
        if self.cur < len(self.pages):
            self.pages[self.cur] = url
        else:
            self.pages.append(url)
        self.last = self.cur

    def back(self, steps: int) -> str:
        self.cur = max(0, self.cur - steps)
        return self.pages[self.cur]

    def forward(self, steps: int) -> str:
        self.cur = min(self.last, self.cur + steps)
        return self.pages[self.cur]
```

## Approach 2: Two stacks
**Idea.** A back stack whose top is the current page and a forward stack; moving pops from one and pushes onto the other; visiting clears the forward stack. Stacks are taught on Day 8.

**Why it works.** The back stack holds the history up to the current page, and the forward stack holds the pages after it in reverse; moves transfer pages between them one at a time [Certain].

**Complexity.** Time O(steps) per move, O(1) amortised per visit (clearing is paid for by the pushes), space O(n) [Certain].

```python
class BrowserHistory:
    def __init__(self, homepage: str):
        self.back_stack, self.fwd = [homepage], []

    def visit(self, url: str) -> None:
        self.back_stack.append(url)
        self.fwd.clear()

    def back(self, steps: int) -> str:
        while steps and len(self.back_stack) > 1:
            self.fwd.append(self.back_stack.pop())
            steps -= 1
        return self.back_stack[-1]

    def forward(self, steps: int) -> str:
        while steps and self.fwd:
            self.back_stack.append(self.fwd.pop())
            steps -= 1
        return self.back_stack[-1]
```

## Interview choice
Approach 1 [Likely]: O(1) for everything and very little code.
