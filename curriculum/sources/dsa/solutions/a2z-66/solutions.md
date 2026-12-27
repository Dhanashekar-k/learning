# Find row with maximum 1's: solutions

[Find row with maximum 1's (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/find-row-with-maximum-1's?category=2d-arrays&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Count every row.

**Complexity.** Time O(n · m), space O(1) [Certain].

```python
class Solution:
    def rowWithMax1s(self, mat: List[List[int]]) -> int:
        best, ans = 0, -1
        for i, row in enumerate(mat):
            c = sum(row)
            if c > best:
                best, ans = c, i
        return ans
```

## Approach 1: Lower bound of 1 in each row
**Idea.** Binary search per row. Taught on Day 10.

**Why it works.** In a sorted 0/1 row, the 1s occupy [first, m), so the count is m − first [Certain].

**Complexity.** Time O(n log m), space O(1) [Certain].

```python
class Solution:
    def rowWithMax1s(self, mat: List[List[int]]) -> int:
        best, ans = 0, -1
        for i, row in enumerate(mat):
            lo, hi = 0, len(row)
            while lo < hi:
                mid = (lo + hi) // 2
                if row[mid] == 1:
                    hi = mid
                else:
                    lo = mid + 1
            if len(row) - lo > best:
                best, ans = len(row) - lo, i
        return ans
```

## Approach 2: Staircase walk from the top right
**Idea.** Move left while you see 1s, down otherwise; the row where you last moved left is the answer.

**Why it works.** The column pointer only moves left, and it moves left in row i exactly when row i has more 1s than every earlier row, so the last such row is the first row with the maximum [Certain].

**Complexity.** Time O(n + m), space O(1) [Certain].

```python
class Solution:
    def rowWithMax1s(self, mat: List[List[int]]) -> int:
        n, m = len(mat), len(mat[0])
        c, ans = m - 1, -1
        for i in range(n):
            while c >= 0 and mat[i][c] == 1:
                c -= 1
                ans = i
        return ans
```

## Interview choice
Approach 2 if asked for the best bound; Approach 1 otherwise [Likely].
