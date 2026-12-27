# Pascal's Triangle III: model 7-step loop

[Pascal's Triangle III (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/pascals-triangle-iii?category=faqs-medium&source=strivers-a2z-dsa-sheet) · Day 6, optional · Tools allowed: Days 1 to 6 (prefix sums and difference arrays, Day 6; hash maps, Day 3)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: return the entry at row r, column c of Pascal's triangle, both 1-based (that is C(r − 1, c − 1)); signature `pascalTriangleIII(self, r, c)` [Unclear]. This is the remaining variation of Striver's three Pascal problems; the site's numbering may differ.

## 1. Constraints
- 1 ≤ c ≤ r ≤ about 30 [Unclear].
- The multiplicative formula is O(c) [Certain].

**Common wrong turn here:** building the whole triangle up to row r.

## 2. Contract
- **Input:** r and c (1-based).
- **Output:** C(r − 1, c − 1) [Certain].
- **Edge cases the output must handle:**
  - c = 1 or c = r (1);
  - r = 1;
  - the middle of a large row.

**Common wrong turn here:** returning C(r, c) without the −1 shifts.

## 3. Brute force
Build rows 1..r with Pascal's rule and read entry c. Time O(r^2), space O(r) [Certain].

**Common wrong turn here:** keeping all rows.

## 4. Target complexity
O(min(c, r − c)) [Certain].

**Common wrong turn here:** factorials (three big products).

## 5. Redundancy
> Building every row computes entries that are never read, though one entry is a product of k = c − 1 factors (n − i) / (i + 1) with n = r − 1.

**Common wrong turn here:** not naming the product formula.

## 6. Tool and invariant
> With n = r − 1 and k = min(c − 1, n − c + 1), the running value after i steps is C(n, i), updated by × (n − i) then // (i + 1).

**Common wrong turn here:** dividing before multiplying.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. n = r − 1, k = min(c − 1, n − (c − 1)).
2. res = 1; for i in range(k): res = res * (n − i) // (i + 1).
3. Return res.

| Input | Expected | What it catches |
|---|---|---|
| `r = 5, c = 3` | `6` | the ordinary case |
| `r = 1, c = 1` | `1` | top |
| `r = 4, c = 4` | `1` | right edge |
| `r = 6, c = 2` | `5` | near the edge |

**Common wrong turn here:** no edge-entry test.

## If you got stuck
- **At step 3:** a comprehension gap. Write row 5 and read column 3.
- **At step 5:** the real algorithmic difficulty. Which binomial coefficient is this?
- **At step 7:** an implementation problem. Use the symmetric smaller k.
