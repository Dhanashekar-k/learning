# Add one to a number represented by LL: model 7-step loop

[Add one to a number represented by LL (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/add-one-to-a-number-represented-by-ll?category=faqs--medium&source=strivers-a2z-dsa-sheet) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists and fast/slow pointers, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `addOne(self, head)`; digits are stored most significant first with no leading zeros (except the number 0) [Unclear]. Nodes are LeetCode-style `ListNode(val, next)`; the site's class may name the fields differently [Unclear].

## 1. Constraints
- 1 ≤ length ≤ 10^5 [Unclear].
- One or two passes [Certain].

**Common wrong turn here:** converting to an integer, which is fine in Python but overflows in fixed-width languages.

## 2. Contract
- **Input:** `head`.
- **Output:** the list of digits of the number plus one [Certain].
- **Edge cases the output must handle:**
  - all 9s (a new leading 1);
  - last digit below 9;
  - the number 0.

**Common wrong turn here:** adding one at the most significant end.

## 3. Brute force
Read the digits into an integer, add one, rebuild. Time O(n), space O(n) [Certain].

**Common wrong turn here:** dropping the new leading digit.

## 4. Target complexity
O(n) time, O(1) extra space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Converting through an integer copies every digit, though only the trailing 9s and the digit before them change.

**Common wrong turn here:** not naming the last non-9 digit.

## 6. Tool and invariant
> Find the last node whose digit is not 9 (or a new leading node if none); increment it and set every later digit to 0.

**Common wrong turn here:** incrementing the last digit only and forgetting the carry.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Walk to find the last non-9 node.
2. If none, prepend a 0 node and use it.
3. Increment it; zero everything after.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3]` | `[1, 2, 4]` | the ordinary case |
| `head = [9, 9]` | `[1, 0, 0]` | all 9s |
| `head = [1, 9, 9]` | `[2, 0, 0]` | carry |
| `head = [0]` | `[1]` | zero |

**Common wrong turn here:** no all-9s test.

## If you got stuck
- **At step 3:** a comprehension gap. Add one to [1, 9, 9] by hand.
- **At step 5:** the real algorithmic difficulty. Which digits change?
- **At step 7:** an implementation problem. Prepend a node when every digit is 9.
