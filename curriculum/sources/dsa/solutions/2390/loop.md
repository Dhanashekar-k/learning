# 2390. Removing Stars From a String: model 7-step loop

[LeetCode 2390](https://leetcode.com/problems/removing-stars-from-a-string/) · Day 8, core · Tools allowed: Days 1 to 8 (stacks).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Length up to 10^5; lowercase letters and `*`; every star has a letter to remove [Likely].
- Deleting from the middle of a string is O(n) each, O(n^2) = 10^10 overall: too slow; O(n) fits [Certain].

**Common wrong turn here:** building the result with `s = s[:i-1] + s[i+1:]`, which copies the string each time.

## 2. Contract
- **Input:** a string `s`.
- **Output:** the string after each star removes itself and the closest non-star character to its left, applied left to right [Certain].
- **Edge cases the output must handle:**
  - everything removed (`"erase*****"` gives `""`);
  - no stars;
  - a star right after the first letter;
  - consecutive stars.

**Common wrong turn here:** letting a star remove another star.

## 3. Brute force
Repeatedly find the first star and delete it together with the character before it. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** deleting the character after the star.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** counting stars and dropping that many letters from the end, which ignores letters after the stars.

## 5. Redundancy
> The brute force rescans and rebuilds the string for every star, though a star always removes the most recent letter still kept.

**Common wrong turn here:** "string deletion is slow" without the most-recent-letter observation.

## 6. Tool and invariant
> A stack of the letters kept so far: a letter is pushed, a star pops the top, and after the scan the stack read bottom to top is the answer.

**Common wrong turn here:** joining the stack in reverse.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `st = []`.
2. For each character: if it is `*`, pop; else push.
3. Return `"".join(st)`.

| Input | Expected | What it catches |
|---|---|---|
| `s = "leet**cod*e"` | `"lecoe"` | the ordinary case |
| `s = "erase*****"` | `""` | everything removed |
| `s = "abc"` | `"abc"` | no stars |
| `s = "a*b"` | `"b"` | a star after the first letter |
| `s = "ab**c"` | `"c"` | consecutive stars |

**Common wrong turn here:** testing without consecutive stars, where a star-removes-star bug is invisible.

## If you got stuck
- **At step 3:** a comprehension gap. Apply the stars of the first example one at a time by hand.
- **At step 5:** the real algorithmic difficulty here is small: "closest to the left that is still there" is the top of a stack.
- **At step 7:** an implementation problem. Push letters only, pop on stars, join in order.
