# Sum of Highest and Lowest Frequency: model 7-step loop

[Sum of Highest and Lowest Frequency (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/sum-of-highest-and-lowest-frequency?category=basic-hashing&source=strivers-a2z-dsa-sheet) · Day 3, optional · Tools allowed: Days 1 to 3 (hash maps, sets and counting, Day 3)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: the largest count plus the smallest count among values that appear; signature `sumHighestAndLowestFrequency(self, nums)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5 [Unclear].
- Counting is O(n) [Certain].

**Common wrong turn here:** adding the most and least frequent values instead of their frequencies.

## 2. Contract
- **Input:** `nums`.
- **Output:** max frequency + min frequency over the distinct values [Certain].
- **Edge cases the output must handle:**
  - one distinct value (2 × n);
  - all distinct (2);
  - ties.

**Common wrong turn here:** counting values that do not appear as frequency 0.

## 3. Brute force
Count each distinct value with a scan. Time O(n · d), space O(d) [Certain].

**Common wrong turn here:** returning the difference.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** sorting.

## 5. Redundancy
> Counting each value by a separate scan repeats the pass d times, though one hash-map pass gives every count.

**Common wrong turn here:** not naming the frequency map.

## 6. Tool and invariant
> After one counting pass, the answer is max(counts) + min(counts).

**Common wrong turn here:** including zero counts.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Count with a dict.
2. Take max and min of the counts.
3. Return their sum.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 2, 3, 3, 3]` | `4` | the ordinary case |
| `nums = [5, 5, 5]` | `6` | one distinct value |
| `nums = [1, 2, 3]` | `2` | all distinct |
| `nums = [4]` | `2` | one element |

**Common wrong turn here:** no single-value test.

## If you got stuck
- **At step 3:** a comprehension gap. What are the counts in the first test?
- **At step 5:** the real algorithmic difficulty. What does one counting pass give?
- **At step 7:** an implementation problem. Use the counts, not the values.
