# 160. Intersection of Two Linked Lists: solutions

[LeetCode 160](https://leetcode.com/problems/intersection-of-two-linked-lists/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The checker builds the two lists with a shared tail and returns the value of the node found (None if none).

## Brute force
**Idea.** Set of A's nodes.

**Complexity.** Time O(m + n), space O(m) [Certain].

```python
class Solution:
    def getIntersectionNode(self, headA: ListNode, headB: ListNode) -> Optional[ListNode]:
        seen = set()
        while headA:
            seen.add(id(headA))
            headA = headA.next
        while headB:
            if id(headB) in seen:
                return headB
            headB = headB.next
        return None
```

## Approach 1: Two switching pointers
**Idea.** Each pointer walks both lists. Taught on Day 12.

**Why it works.** With private lengths a and b and shared tail c, pointer p reaches the intersection after a + c + b steps and so does q (b + c + a); if there is no intersection both reach None after a + b steps [Certain].

**Complexity.** Time O(m + n), space O(1) [Certain].

```python
class Solution:
    def getIntersectionNode(self, headA: ListNode, headB: ListNode) -> Optional[ListNode]:
        p, q = headA, headB
        while p is not q:
            p = p.next if p else headB
            q = q.next if q else headA
        return p
```

## Interview choice
Approach 1 [Likely]; the length-difference method is an equivalent alternative.
