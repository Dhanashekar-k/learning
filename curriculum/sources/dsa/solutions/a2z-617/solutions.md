# Add one to a number represented by LL: solutions

[Add one to a number represented by LL (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/add-one-to-a-number-represented-by-ll?category=faqs--medium&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker compares the digits of the returned list.

## Brute force
**Idea.** Through a Python integer.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def addOne(self, head: Optional[ListNode]) -> Optional[ListNode]:
        digits = []
        while head:
            digits.append(str(head.val))
            head = head.next
        dummy = cur = ListNode(0)
        for d in str(int("".join(digits)) + 1):
            cur.next = ListNode(int(d))
            cur = cur.next
        return dummy.next
```

## Approach 1: Last non-9 digit
**Idea.** Increment it and zero the tail.

**Why it works.** Adding one turns the trailing run of 9s into 0s and adds one to the digit before them; if every digit is 9, a new leading 1 appears [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def addOne(self, head: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        last = dummy
        cur = head
        while cur:
            if cur.val != 9:
                last = cur
            cur = cur.next
        last.val += 1
        cur = last.next
        while cur:
            cur.val = 0
            cur = cur.next
        return dummy if dummy.val else head
```

## Interview choice
Approach 1 [Likely]; reversing, adding and reversing back is the other common answer.
