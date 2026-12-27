# 239. Sliding Window Maximum: solutions

[LeetCode 239](https://leetcode.com/problems/sliding-window-maximum/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Take the maximum of every window directly.

**Complexity.** Time O(n·k), space O(1) beyond the output [Certain].

```python
class Solution:
    def maxSlidingWindow(self, nums: List[int], k: int) -> List[int]:
        out = []
        for i in range(len(nums) - k + 1):
            best = nums[i]
            for j in range(i + 1, i + k):
                if nums[j] > best:
                    best = nums[j]
            out.append(best)
        return out
```

## Approach 1: Monotonic deque of indices
**Idea.** Keep the indices of the remaining candidates with decreasing values; the front is the maximum. Taught on Day 9.

**Why it works.** Invariant: the deque holds, in index order, exactly the indices in the current window that have no larger-or-equal element to their right within the window; their values strictly decrease. A popped element is dominated by a later, at-least-as-large element that stays in the window at least as long, so it can never be a maximum again. The maximum of the window has nothing larger to its right, so it is in the deque, and being the largest it is at the front. Each index is pushed and popped at most once [Certain].

**Complexity.** Time O(n), space O(k) [Certain].

```python
from collections import deque

class Solution:
    def maxSlidingWindow(self, nums: List[int], k: int) -> List[int]:
        dq, out = deque(), []
        for i, x in enumerate(nums):
            while dq and nums[dq[-1]] <= x:
                dq.pop()
            dq.append(i)
            if dq[0] <= i - k:
                dq.popleft()
            if i >= k - 1:
                out.append(nums[dq[0]])
        return out
```

## Approach 2: Block prefix and suffix maxima
**Idea.** Cut the array into blocks of size k. For each position, store the maximum from its block's start to it (prefix) and from it to its block's end (suffix). A window `[i, i + k − 1]` spans at most two blocks, so its maximum is `max(suffix[i], prefix[i + k − 1])`. The prefix idea is from Day 6.

**Why it works.** If `i` is a block start the window is exactly one block and both values equal its maximum. Otherwise the window splits at the block boundary between i and i + k − 1 into a tail of one block (covered by `suffix[i]`) and a head of the next (covered by `prefix[i + k − 1]`) [Certain].

**Complexity.** Time O(n), space O(n) [Certain]. No deque logic, so it is harder to get wrong, and it parallelises.

```python
class Solution:
    def maxSlidingWindow(self, nums: List[int], k: int) -> List[int]:
        n = len(nums)
        pre, suf = nums[:], nums[:]
        for i in range(1, n):
            if i % k:
                pre[i] = max(pre[i - 1], nums[i])
        for i in range(n - 2, -1, -1):
            if (i + 1) % k:
                suf[i] = max(suf[i + 1], nums[i])
        return [max(suf[i], pre[i + k - 1]) for i in range(n - k + 1)]
```

## Approach 3: Max-heap with lazy deletion
**Idea.** Push `(−value, index)`; before reading the top, pop entries whose index has left the window. Heaps are taught on Day 18.

**Why it works.** The heap contains every element of the current window (plus some expired ones); after discarding expired tops, the top is the largest element still inside [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
import heapq

class Solution:
    def maxSlidingWindow(self, nums: List[int], k: int) -> List[int]:
        heap, out = [], []
        for i, x in enumerate(nums):
            heapq.heappush(heap, (-x, i))
            if i >= k - 1:
                while heap[0][1] <= i - k:
                    heapq.heappop(heap)
                out.append(-heap[0][0])
        return out
```

## Interview choice
Approach 1 [Likely]; this is the canonical monotonic-deque problem. Explain why popped elements are dominated. Approach 3 is an acceptable first answer if you then improve it.
