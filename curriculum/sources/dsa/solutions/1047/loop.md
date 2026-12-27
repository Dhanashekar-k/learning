# 1047. Remove All Adjacent Duplicates In String: model 7-step loop

[LeetCode 1047](https://leetcode.com/problems/remove-all-adjacent-duplicates-in-string/) · Test 7, cold · Best tool: a stack of characters (Day 8).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s) ≤ 10^5; lowercase letters [Likely].
- Repeated scanning and deleting is O(n^2) = 10^10 in the worst case; a stack is O(n) [Certain].

**Common wrong turn here:** `str.replace` in a loop for each doubled letter.

## 2. Contract
- **Input:** `s`.
- **Output:** the string after repeatedly removing two adjacent equal letters until none remain (the result is unique) [Certain].
- **Edge cases the output must handle:**
  - everything cancels (empty string);
  - nothing cancels;
  - cascading removals ("abba").

**Common wrong turn here:** removing triples at once ("aaa" leaves "a").

## 3. Brute force
Scan for the first adjacent equal pair, delete it, and repeat until none. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** restarting the scan only after the deleted spot, which misses new pairs formed to its left.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** two pointers without a write-back stack.

## 5. Redundancy
> Rescanning from the start after each deletion repeats work, though a deletion can only create a new pair at the junction it closes, which is exactly the top of a stack of kept characters.

**Common wrong turn here:** "scans repeat" without naming the junction.

## 6. Tool and invariant
> After processing a prefix, the stack holds that prefix fully reduced (no adjacent equal pair); the next character either cancels the top or is pushed.

**Common wrong turn here:** comparing with the previous input character instead of the stack top.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Empty stack.
2. For each character: pop if equal to the top, else push.
3. Join the stack.

| Input | Expected | What it catches |
|---|---|---|
| `s = "abbaca"` | `"ca"` | the ordinary case |
| `s = "azxxzy"` | `"ay"` | cascading removals |
| `s = "aa"` | `""` | everything cancels |
| `s = "aaa"` | `"a"` | odd run |
| `s = "abc"` | `"abc"` | nothing cancels |

**Common wrong turn here:** no odd-run test.

## If you got stuck
- **At step 3:** a comprehension gap. Reduce "azxxzy" by hand.
- **At step 5:** the real algorithmic difficulty here is small: new pairs form only at the junction.
- **At step 7:** an implementation problem. Compare with the stack top.
