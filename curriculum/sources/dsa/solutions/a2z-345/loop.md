# Second Highest Occurring Element: model 7-step loop

[Second Highest Occurring Element (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/second-highest-occurring-element?category=basic-hashing&source=strivers-a2z-dsa-sheet) · Day 3, optional · Tools allowed: Days 1 to 3 (hash maps, sets and counting, Day 3)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: return the element whose frequency is the second highest distinct frequency; if several elements have that frequency, return the smallest; if there is no second distinct frequency, return −1. Signature `secondMostFrequentElement(self, nums)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5 [Unclear].
- Counting is O(n) [Certain].

**Common wrong turn here:** returning the second most frequent element by sorting elements instead of frequencies.

## 2. Contract
- **Input:** `nums`.
- **Output:** the smallest element with the second highest distinct frequency, or −1 [Certain].
- **Edge cases the output must handle:**
  - all frequencies equal (−1);
  - ties at the second frequency (smallest element);
  - one element.

**Common wrong turn here:** treating a tie at the top frequency as the second frequency.

## 3. Brute force
For each distinct value, count it by scanning the array; then pick by frequency. Time O(n · d), space O(d) [Certain].

**Common wrong turn here:** counting the same value repeatedly inside a loop over all elements.

## 4. Target complexity
O(n) time, O(d) space [Certain].

**Common wrong turn here:** sorting the array.

## 5. Redundancy
> Counting each distinct value by a fresh scan repeats the pass d times, though one pass with a hash map counts every value at once.

**Common wrong turn here:** not naming the frequency map.

## 6. Tool and invariant
> After counting, let f1 > f2 be the two largest distinct frequencies; the answer is min of the values with frequency f2.

**Common wrong turn here:** choosing the element with the second largest count when the top count is shared by two elements.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Count with a dict.
2. Find the distinct frequencies sorted descending.
3. Return min(value with frequency f2) or −1.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 2, 3, 3, 3]` | `2` | the ordinary case |
| `nums = [4, 4, 5, 5]` | `-1` | all equal frequencies |
| `nums = [7]` | `-1` | one element |
| `nums = [1, 1, 1, 9, 9, 8, 8]` | `8` | tie at the second frequency |

**Common wrong turn here:** no tie test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the frequency of each value in the first test.
- **At step 5:** the real algorithmic difficulty. What does one counting pass give you?
- **At step 7:** an implementation problem. Work with distinct frequencies, not ranks of elements.
