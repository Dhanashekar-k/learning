# 2130. Maximum Twin Sum of a Linked List: solutions

[LeetCode 2130](https://leetcode.com/problems/maximum-twin-sum-of-a-linked-list/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each node in the first half, walk to its twin.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def pairSum(self, head: Optional[ListNode]) -> int:
        n, node = 0, head
        while node:
            n += 1
            node = node.next
        best, node = 0, head
        for i in range(n // 2):
            twin = head
            for _ in range(n - 1 - i):
                twin = twin.next
            best = max(best, node.val + twin.val)
            node = node.next
        return best
```

## Approach 1: Copy to an array
**Idea.** Read the values into a list and pair `a[i]` with `a[n − 1 − i]`.

**Why it works.** Direct indexing of the twin definition [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def pairSum(self, head: Optional[ListNode]) -> int:
        a = []
        while head:
            a.append(head.val)
            head = head.next
        n = len(a)
        return max(a[i] + a[n - 1 - i] for i in range(n // 2))
```

## Approach 2: Reverse the second half in place
**Idea.** Fast and slow pointers find the middle; reverse the second half; walk both halves together. Taught on Day 12.

**Why it works.** With even n, after the loop slow is at index n/2. Reversing from there makes the k-th node of the reversed half the original node n − 1 − k, the twin of the first half's k-th node [Certain].

**Complexity.** Time O(n), space O(1) [Certain]. It modifies the list; reverse back if the caller needs it intact.

```python
class Solution:
    def pairSum(self, head: Optional[ListNode]) -> int:
        slow = fast = head
        while fast:
            slow = slow.next
            fast = fast.next.next
        prev = None
        while slow:
            slow.next, prev, slow = prev, slow, slow.next
        best, a, b = 0, head, prev
        while b:
            best = max(best, a.val + b.val)
            a, b = a.next, b.next
        return best
```

## Approach 3: Stack of the first half
**Idea.** Push the first half's values; while walking the second half, pop to get each node's twin.

**Why it works.** Popping returns the first half in reverse, which aligns position n/2 + k with position n/2 − 1 − k, its twin [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def pairSum(self, head: Optional[ListNode]) -> int:
        stack, slow, fast = [], head, head
        while fast:
            stack.append(slow.val)
            slow = slow.next
            fast = fast.next.next
        best = 0
        while slow:
            best = max(best, slow.val + stack.pop())
            slow = slow.next
        return best
```

## Interview choice
Approach 2 [Likely] if O(1) space is asked; otherwise Approach 1 is the honest first answer.
