# Length of loop in LL: solutions

[Length of loop in LL (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/length-of-loop-in-ll?category=faqs--medium&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker builds the cycle from pos.

## Brute force
**Idea.** Step indices in a dict.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def lengthOfLoop(self, head: Optional[ListNode]) -> int:
        step, i = {}, 0
        while head:
            if id(head) in step:
                return i - step[id(head)]
            step[id(head)] = i
            head, i = head.next, i + 1
        return 0
```

## Approach 1: Floyd, then one lap
**Idea.** Meet inside the cycle and count around it. Taught on Day 12.

**Why it works.** Floyd's pointers can only meet on the cycle; a full lap from any cycle node visits each cycle node once [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def lengthOfLoop(self, head: Optional[ListNode]) -> int:
        slow = fast = head
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
            if slow is fast:
                count, cur = 1, slow.next
                while cur is not slow:
                    cur = cur.next
                    count += 1
                return count
        return 0
```

## Interview choice
Approach 1 [Likely].
