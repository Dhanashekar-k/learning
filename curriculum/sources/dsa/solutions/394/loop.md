# 394. Decode String: model 7-step loop

[LeetCode 394](https://leetcode.com/problems/decode-string/) · Day 8, core · Tools allowed: Days 1 to 8 (stacks).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Input length up to 30; repeat counts between 1 and 300; the input is valid; the output is at most 10^5 characters [Likely].
- The output size, not the input size, sets the cost: any method must write up to 10^5 characters [Certain].

**Common wrong turn here:** assuming counts are single digits; `"10[a]"` is valid.

## 2. Contract
- **Input:** an encoded string `s` such as `"3[a2[c]]"`.
- **Output:** the decoded string, where `k[x]` means x repeated k times, nesting allowed [Certain].
- **Edge cases the output must handle:**
  - multi-digit counts;
  - nesting (`"3[a2[c]]"`);
  - letters outside any bracket (`"2[abc]3[cd]ef"`);
  - no brackets at all.

**Common wrong turn here:** dropping the letters that come before an inner bracket inside an outer one (`"3[a2[c]]"` loses the `a`).

## 3. Brute force
Repeatedly find an innermost `k[...]` (a bracket pair with no bracket inside), replace it with its expansion, and repeat until no bracket is left. Time O(output × nesting depth) with string rebuilding, space O(output) [Certain].

**Common wrong turn here:** expanding the outermost bracket first, which needs the inner part already decoded.

## 4. Target complexity
O(output length) [Certain].

**Common wrong turn here:** trying to compute the length first; unnecessary here.

## 5. Redundancy
> The brute force rescans the whole string for an innermost bracket after every expansion, though when a `]` arrives the bracket it closes is the most recently opened one.

**Common wrong turn here:** "it copies strings"; the repeated search is the structural waste.

## 6. Tool and invariant
> A stack of (text built before this bracket, repeat count) pairs plus the current text: `[` pushes the current text and count and starts fresh, `]` pops and sets the current text to `previous + count × current`, so the current text is always the decoded content of the innermost open bracket.

**Common wrong turn here:** keeping one global count variable, which nested brackets overwrite.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `cur = ""`, `num = 0`, `st = []`.
2. Digit: `num = num * 10 + digit`. Letter: append to `cur`.
3. `[`: push `(cur, num)`, reset `cur = ""`, `num = 0`. `]`: pop `(prev, k)`, set `cur = prev + cur * k`.
4. Return `cur`.

| Input | Expected | What it catches |
|---|---|---|
| `s = "3[a]2[bc]"` | `"aaabcbc"` | the ordinary case |
| `s = "3[a2[c]]"` | `"accaccacc"` | nesting with a letter before the inner bracket |
| `s = "2[abc]3[cd]ef"` | `"abcabccdcdcdef"` | trailing letters |
| `s = "abc"` | `"abc"` | no brackets |
| `s = "10[a]"` | `"aaaaaaaaaa"` | a two-digit count |
| `s = "1[a1[b]]"` | `"ab"` | count 1 at two levels |

**Common wrong turn here:** testing only single-digit counts.

## If you got stuck
- **At step 3:** a comprehension gap. Decode `"3[a2[c]]"` by hand from the inside out.
- **At step 5:** the real algorithmic difficulty. Inside-out evaluation means "finish the most recently opened bracket first": a stack.
- **At step 7:** an implementation problem. Save both the text so far and the count when you see `[`.
