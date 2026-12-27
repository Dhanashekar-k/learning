# 271. Encode and Decode Strings: model 7-step loop

[LeetCode 271](https://leetcode.com/problems/encode-and-decode-strings/) · Day 7, coverage set · Tools allowed: Days 1 to 7 (string building and parsing; the design pattern is a length header).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 200 strings, each up to 200 characters; any of the 256 ASCII characters may appear [Likely].
- Sizes are tiny, so any linear scheme is fast; the real constraint is "any character may appear", which rules out choosing a delimiter the data cannot contain [Certain].

**Common wrong turn here:** picking a "rare" delimiter such as `"#"` or `"|"`; with arbitrary characters, no delimiter is safe on its own.

## 2. Contract
- **Input:** a class `Codec` with `encode(strs) -> str` and `decode(s) -> List[str]`.
- **Output:** for every list `strs`, `decode(encode(strs)) == strs` [Certain].
- **Edge cases the output must handle:**
  - empty strings in the list, including a list of only empty strings;
  - strings containing whatever separator or digits the scheme uses;
  - strings that look like the scheme's own headers (`"3#ab"`);
  - one string.

**Common wrong turn here:** testing only round trips of ordinary words, which every broken scheme passes.

## 3. Brute force
Escape the separator inside each string (for example, double every backslash and write `\,` for a comma), join with commas, and parse character by character when decoding. Time O(total length), space O(total length); correct, but every character must be inspected and the escaping rules are easy to get wrong [Certain].

**Common wrong turn here:** escaping the separator but not the escape character itself, so a string ending in a backslash breaks decoding.

## 4. Target complexity
O(total length) for both encode and decode [Certain].

**Common wrong turn here:** thinking the brute force is too slow; it is linear, and the improvement is in simplicity and robustness.

## 5. Redundancy
> The escaping scheme inspects and protects every character of the data from the separator, though writing each string's length in front of it makes the boundaries unambiguous without looking inside the strings at all.

**Common wrong turn here:** saying "escaping is slow"; it is the fragility, not the speed.

## 6. Tool and invariant
> Write each string as its length, a `#`, then the string itself; when decoding at position i, the digits up to the next `#` are a length L, and the next L characters are exactly one original string, whatever they contain.

**Common wrong turn here:** searching for the next `#` after the length to find the end of the string; the end is found by counting L characters, never by searching.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `encode`: for each string `w`, append `f"{len(w)}#{w}"`; join.
2. `decode`: `i = 0`; while `i < len(s)`: find `j = s.index("#", i)`; `L = int(s[i:j])`; append `s[j + 1 : j + 1 + L]`; set `i = j + 1 + L`.
3. The table's expected value is the original list, because the test is a round trip.

| Input | Expected | What it catches |
|---|---|---|
| `strs = ["neet", "code", "love", "you"]` | `["neet", "code", "love", "you"]` | ordinary words |
| `strs = [""]` | `[""]` | a single empty string |
| `strs = ["", "", ""]` | `["", "", ""]` | only empty strings |
| `strs = ["3#ab", "#", "12#"]` | `["3#ab", "#", "12#"]` | strings that look like headers |
| `strs = ["a,b", "\\", ","]` | `["a,b", "\\", ","]` | separators and backslashes in the data |

**Common wrong turn here:** in `decode`, searching for `#` from position 0 or from the end of the previous header rather than from `i`.

## If you got stuck
- **At step 3:** a comprehension gap. State the requirement as an equation, `decode(encode(x)) == x` for every x, and try to break a delimiter scheme with one input.
- **At step 5:** the real algorithmic difficulty. Delimiters fail because the data can contain them; lengths do not live in the data, so they cannot collide with it.
- **At step 7:** an implementation problem. Parse the length up to the first `#` after `i`, then jump by L; never search inside a string's body.
