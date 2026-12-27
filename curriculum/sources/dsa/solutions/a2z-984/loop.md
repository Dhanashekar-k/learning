# Reverse every word in a string: model 7-step loop

[Reverse Words in a String (LeetCode 151, Striver A2Z item)](https://leetcode.com/problems/reverse-words-in-a-string/) · Day 3, optional · Tools allowed: Days 1 to 3 (hash maps, sets and counting, Day 3)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s) ≤ 10^4; letters, digits and spaces; at least one word [Likely].
- One pass [Certain].

**Common wrong turn here:** reversing the characters of the whole string.

## 2. Contract
- **Input:** `s`.
- **Output:** the words of s in reverse order, joined by single spaces, without leading or trailing spaces [Certain].
- **Edge cases the output must handle:**
  - leading and trailing spaces;
  - several spaces between words;
  - one word.

**Common wrong turn here:** keeping multiple spaces between words.

## 3. Brute force
Scan characters to collect words manually, then prepend each word to the result string. Time O(n · w) because of prepends, space O(n) [Certain].

**Common wrong turn here:** splitting on a single space, which creates empty words.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Prepending words copies the result each time, though collecting words in a list and reversing it once does the same in linear time.

**Common wrong turn here:** not naming the copy cost.

## 6. Tool and invariant
> `s.split()` yields the words without empty strings; reversing that list and joining with ' ' gives the answer.

**Common wrong turn here:** using s.split(' '), which keeps empty strings.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. words = s.split().
2. Reverse the list.
3. Join with single spaces.

| Input | Expected | What it catches |
|---|---|---|
| `s = "the sky is blue"` | `"blue is sky the"` | the ordinary case |
| `s = "  hello world  "` | `"world hello"` | outer spaces |
| `s = "a good   example"` | `"example good a"` | inner spaces |
| `s = "one"` | `"one"` | one word |

**Common wrong turn here:** no multiple-space test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the words of the third test.
- **At step 5:** the real algorithmic difficulty. What makes repeated prepending slow?
- **At step 7:** an implementation problem. Use split() with no argument.
