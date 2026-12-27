# Segregate odd and even nodes in Linked List: solutions

[Odd Even Linked List (LeetCode 328, Striver A2Z item)](https://leetcode.com/problems/odd-even-linked-list/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Collect by position and rebuild.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def oddEvenList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        vals = []
        while head:
            vals.append(head.val)
            head = head.next
        order = vals[0::2] + vals[1::2]
        dummy = cur = ListNode(0)
        for v in order:
            cur.next = ListNode(v)
            cur = cur.next
        return dummy.next
```

## Approach 1: Two chains relinked in place
**Idea.** Odd chain and even chain. Taught on Day 12.

**Why it works.** Each step moves one node to the end of its chain without disturbing the unread part; when the even pointer runs out, every node is in its chain in original order, and joining the chains gives the answer [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def oddEvenList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        if head is None:
            return None
        odd, even = head, head.next
        even_head = even
        while even and even.next:
            odd.next = even.next
            odd = odd.next
            even.next = odd.next
            even = even.next
        odd.next = even_head
        return head
```

## Interview choice
Approach 1 [Likely].
