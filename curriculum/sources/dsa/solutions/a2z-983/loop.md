# Minimum number of bracket reversals to make an expression balanced: model 7-step loop

[Minimum number of bracket reversals to make an expression balanced (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/minimum-number-of-bracket-reversals-to-make-an-expression-balanced?category=faqs-medium&source=strivers-a2z-dsa-sheet) · Day 3, optional · Tools allowed: Days 1 to 3 (hash maps, sets and counting, Day 3); a counter stands in for the Day 8 stack

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: s contains only '{' and '}'; a reversal flips one bracket; return the fewest reversals that make s balanced, or −1 if impossible. Signature `countMinReversals(self, s)` [Unclear].

## 1. Constraints
- 1 ≤ len(s) ≤ 10^5 [Unclear].
- Trying all flips is 2^n; one pass with a counter is O(n) [Certain].

**Common wrong turn here:** flipping every unmatched bracket individually.

## 2. Contract
- **Input:** `s`.
- **Output:** the minimum number of reversals, or −1 for odd length [Certain].
- **Edge cases the output must handle:**
  - odd length (−1);
  - already balanced (0);
  - '}}{{' (2).

**Common wrong turn here:** returning 0 for an odd-length string.

## 3. Brute force
Try all subsets of positions to flip, in increasing size, and test balance. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** testing balance with only the final counter, ignoring negative prefixes.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** DP over (position, open count), O(n^2).

## 5. Redundancy
> Enumerating flip sets ignores that matched pairs can be cancelled immediately, leaving a reduced string of the form '}}…}{{…{' whose cost depends only on the two counts.

**Common wrong turn here:** not naming the reduced form.

## 6. Tool and invariant
> Cancel matched pairs with an open counter; the unmatched part is c closers then o openers, and needs ceil(c / 2) + ceil(o / 2) reversals.

**Common wrong turn here:** answering (c + o) / 2, which undercounts when both are odd.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Return −1 if len(s) is odd.
2. Scan: '{' increments open; '}' decrements open if positive, else increments close.
3. Return ceil(close / 2) + ceil(open / 2).

| Input | Expected | What it catches |
|---|---|---|
| `s = "}{{}}{{{"` | `3` | the ordinary case |
| `s = "{{}}"` | `0` | balanced |
| `s = "}}{{"` | `2` | both counts even |
| `s = "}{"` | `2` | both counts odd |
| `s = "{{{"` | `-1` | odd length |

**Common wrong turn here:** no 'both odd' test.

## If you got stuck
- **At step 3:** a comprehension gap. Cancel the matched pairs in the first test.
- **At step 5:** the real algorithmic difficulty. What shape is left after cancelling?
- **At step 7:** an implementation problem. Use ceilings on both counts.
