# Z function: model 7-step loop

[Z function (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/z-function?category=advanced-problems-%28less-asked%29&source=strivers-a2z-dsa-sheet) · Day 37, optional · Tools allowed: Days 1 to 37 (prefix function, rolling hash and Z, Day 37)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: return every 0-based index where pattern occurs in text, using the Z-function; signature `search(self, text, pattern)` [Unclear].

## 1. Constraints
- 1 ≤ |text|, |pattern| ≤ 10^5 [Unclear].
- Z over pattern + separator + text is O(n + m) [Certain].

**Common wrong turn here:** a separator that can appear in the strings.

## 2. Contract
- **Input:** `text`, `pattern`.
- **Output:** the sorted list of match starts (overlaps included) [Certain].
- **Edge cases the output must handle:**
  - overlapping matches;
  - pattern longer than text ([]);
  - pattern equals text.

**Common wrong turn here:** skipping past a match by m (misses overlaps).

## 3. Brute force
Compare the pattern at every start. Time O(n · m), space O(1) [Certain].

**Common wrong turn here:** stopping at n − m − 1.

## 4. Target complexity
O(n + m) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Comparing at every start re-reads text characters, though the Z-function of pattern + '\x00' + text gives each text position's match length against the pattern in one linear pass.

**Common wrong turn here:** not naming the concatenation trick.

## 6. Tool and invariant
> z[i] for a text position i is the longest common prefix of the text there with the pattern, capped by the separator; a match is exactly z[i] = m.

**Common wrong turn here:** reporting i instead of i − m − 1.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. t = pattern + '\x00' + text; Z of t.
2. Collect i − m − 1 where z[i] = m.
3. Return them.

| Input | Expected | What it catches |
|---|---|---|
| `text = "xyzabxyzabxyz", pattern = "xyz"` | `[0, 5, 10]` | the ordinary case |
| `text = "aaaa", pattern = "aa"` | `[0, 1, 2]` | overlaps |
| `text = "abc", pattern = "d"` | `[]` | absent |
| `text = "a", pattern = "a"` | `[0]` | equal |

**Common wrong turn here:** no overlap test.

## If you got stuck
- **At step 3:** a comprehension gap. Build pattern + separator + text for the second test.
- **At step 5:** the real algorithmic difficulty. What does z[i] = m mean there?
- **At step 7:** an implementation problem. Convert indices back to text positions.
