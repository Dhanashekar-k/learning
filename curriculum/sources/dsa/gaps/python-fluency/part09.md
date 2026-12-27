# Python fluency, Part 9: bits, big integers, integer bitsets, modular arithmetic

## 9.1 Operators and conversions

> **Before you read.** What are `~5`, `-8 >> 1`, `bin(-5)` and `5 & -5`? Does `x & 1 == 0` mean `(x & 1) == 0` in Python?

| Operator | Meaning | Example |
|---|---|---|
| `a & b` | AND | `12 & 10 == 8` |
| `a \| b` | OR | `12 \| 10 == 14` |
| `a ^ b` | XOR | `12 ^ 10 == 6` |
| `~a` | NOT, which for Python ints is `-a - 1` | `~5 == -6` |
| `a << k` | shift left, multiply by `2**k` | `3 << 2 == 12` |
| `a >> k` | shift right, floor-divide by `2**k` | `-8 >> 1 == -4` |

```python
assert 12 & 10 == 8 and 12 | 10 == 14 and 12 ^ 10 == 6
assert ~5 == -6 and ~-1 == 0 and ~0 == -1
assert 3 << 2 == 12 and 13 >> 1 == 6 and -8 >> 1 == -4 and -7 >> 1 == -4   # >> floors, like //
assert bin(10) == "0b1010" and bin(10)[2:] == "1010"
assert bin(-5) == "-0b101"                       # a sign and a magnitude, NOT two's complement
assert format(10, "b") == "1010" and format(10, "08b") == "00001010" and f"{10:032b}".count("1") == 2
assert int("1010", 2) == 10 and int("0b1010", 2) == 10 and int("-101", 2) == -5
assert hex(255) == "0xff" and oct(8) == "0o10" and 0b1010 == 10 and 0xFF == 255 and 0o10 == 8

assert (11).bit_length() == 4 and (0).bit_length() == 0           # number of bits needed
assert (11).bit_count() == 3                                       # 3.10+: number of 1 bits (popcount)
assert bin(11).count("1") == 3                                     # the portable popcount
assert (-11).bit_count() == 3                                      # counts bits of the magnitude

a = 5
assert a ^ a == 0 and a ^ 0 == a and (a ^ 7) ^ 7 == a              # XOR cancels itself
```

### 9.1.1 How Python represents negative numbers for bit operations

[Certain] Bitwise operators act as if every integer were written in two's complement with **infinitely many** sign bits to the left: a non-negative number has infinitely many leading 0s, a negative one infinitely many leading 1s. So `-1` is "...1111", `~x` flips every bit (giving `-x - 1`), `x & -x` isolates the lowest set bit, and right shifts of negatives keep shifting in 1s (floor division by a power of two). `bin()` does not show this pattern; it prints a minus sign and the magnitude. To see the low k bits of a negative number, mask it: `x & ((1 << k) - 1)`.

```python
assert -1 & 0xFF == 0xFF                          # ...11111111 & 11111111
assert -6 & 0xFF == 250 and format(-6 & 0xFF, "08b") == "11111010"
assert ~0b1010 & 0xF == 0b0101                    # flip within 4 bits by masking
assert -5 >> 1 == -3 and -5 // 2 == -3            # shifts of negatives floor
assert (12).to_bytes(2, "big") == b"\x00\x0c" and int.from_bytes(b"\x00\x0c", "big") == 12
assert (-1).to_bytes(1, "big", signed=True) == b"\xff"
```

## 9.2 Single-bit idioms

```python
x = 0b10110                                       # 22
k = 2
assert (x >> k) & 1 == 1                          # test bit k
assert x | (1 << 0) == 0b10111                    # set bit 0
assert x & ~(1 << 1) == 0b10100                   # clear bit 1
assert x ^ (1 << 4) == 0b00110                    # toggle bit 4
assert x & (x - 1) == 0b10100                     # clear the lowest set bit
assert x & -x == 0b00010                          # isolate the lowest set bit
assert 1 << (x.bit_length() - 1) == 0b10000       # isolate the highest set bit
n = 16
assert n > 0 and n & (n - 1) == 0                 # power of two test
n = 4
assert (1 << n) - 1 == 0b1111                     # a mask of n ones
assert [i for i in range(5) if 0b10110 >> i & 1] == [1, 2, 4]   # positions of set bits
```

```python
x = 0b101100
positions = []
while x:                                          # visit set bits from lowest to highest
    low = x & -x                                  # the lowest set bit alone
    positions.append(low.bit_length() - 1)        # its index
    x ^= low                                      # remove it
assert positions == [2, 3, 5]
```

## 9.3 Precedence: Python is not C here

In Python, comparisons bind *more loosely* than `&`, `|`, `^`, so `x & 1 == 0` already means `(x & 1) == 0`. (In C, Java and JavaScript it does not.) Arithmetic binds *more tightly* than shifts, which catches people coming the other way.

```python
assert (4 & 1 == 0) is True                       # (4 & 1) == 0
assert 1 << 3 - 1 == 4                            # 1 << (3 - 1), not (1 << 3) - 1
assert (1 << 3) - 1 == 7
assert 2 + 3 << 1 == 10                           # (2 + 3) << 1
assert 6 >> 1 & 1 == 1                            # (6 >> 1) & 1: shifts bind tighter than &
assert -2 ** 2 == -4                              # and ** binds tighter than unary minus
```

When in doubt, add parentheses; nobody marks you down for them.

## 9.4 Masks as sets (bitmask states)

```python
n = 3
all_masks = list(range(1 << n))                   # every subset of {0, 1, 2}
assert len(all_masks) == 8
mask = 0b101
assert [i for i in range(n) if mask & (1 << i)] == [0, 2]   # members
mask |= 1 << 1                                     # add 1
assert mask == (1 << n) - 1                        # "everyone included"
assert bin(mask).count("1") == 3

subs = []                                          # every non-empty submask of a mask
m = 0b1011
sub = m
while sub:
    subs.append(sub)
    sub = (sub - 1) & m
assert sorted(subs) == [0b0001, 0b0010, 0b0011, 0b1000, 0b1001, 0b1010, 0b1011]
```

## 9.5 32-bit emulation

Python ints never overflow and `~` and `>>` act on an infinitely long two's complement. Problems that assume 32-bit integers (Sum of Two Integers 371, Reverse Bits 190, Number of 1 Bits on negative input) need explicit masking.

```python
MASK = 0xFFFFFFFF                                 # 32 ones
def to_unsigned32(x):
    return x & MASK
def to_signed32(u):
    return u - (1 << 32) if u >= (1 << 31) else u

assert to_unsigned32(-1) == 4294967295 and to_signed32(4294967295) == -1
assert to_signed32(to_unsigned32(-123)) == -123
assert bin(-5 & MASK)[2:] == "1" * 29 + "011"     # the 32-bit pattern of -5
n = 0b1011
assert int(format(n, "032b")[::-1], 2) == 0b11010000000000000000000000000000   # reverse 32 bits
```

## 9.6 Big integers: exact, and what that costs

> **Before you read.** How long does it take to print a number with 100,000 digits?

Measured on CPython 3.14 with numbers of about 100,000 decimal digits (about 337,000 bits):

| Operation | Time |
|---|---|
| `a + b` | 0.017 ms |
| `a % 1_000_000_007` | 0.07 ms |
| `a * b` | 16 ms |
| `str(a)` (conversion to decimal text) | 457 ms (PyPy 3.11: 23 ms) |

[Certain] Addition and reduction by a small modulus are linear in the length; multiplication is super-linear (Karatsuba); converting to decimal text is the slowest of all in CPython, which is why Python 3.11+ refuses `int(str)` and `str(int)` beyond 4300 digits unless you call `sys.set_int_max_str_digits(0)` (§1.5.2). Lessons for contests:
- Reduce modulo M after every operation instead of computing a huge exact value and reducing at the end.
- Never print or parse a huge number in a loop.
- Big integers are fine for occasional exact values (factorials for a small n, comparing fractions by cross-multiplying 64-bit values).

## 9.7 Integers as bitsets

A Python `int` is an arbitrarily long bit array whose bitwise operations run in C over 30-bit digits. That makes it a compact, fast bitset: `bits >> i & 1` tests position i, `bits | (1 << i)` sets it, and one shift-and-or moves every set position at once.

```python
bits = 0
for p in (0, 3):
    bits |= 1 << p                                # the set {0, 3}
shifted = bits << 2                               # every member + 2: {2, 5}
assert [i for i in range(8) if shifted >> i & 1] == [2, 5]
both = bits | shifted                             # union: {0, 2, 3, 5}
assert both.bit_count() == 4                      # 3.10+: popcount of the whole set
LIMIT = 4
assert both & ((1 << (LIMIT + 1)) - 1) == 0b1101  # drop members above LIMIT by masking: {0, 2, 3}
assert (both >> 3) & 1 == 1 and (both >> 4) & 1 == 0
a, b = 0b1100, 0b1010
assert a & b == 0b1000 and a | b == 0b1110 and a ^ b == 0b0110 and a & ~b == 0b0100   # intersection, union, symmetric difference, difference
```

Measured: 1000 shift-or-mask steps on a 10^5-bit integer took 4.2 ms on CPython 3.14 (7 ms on PyPy, whose big integers are slower). A Python loop over the same 10^5 positions would cost about 3 ms per step. The knapsack and subset days (Days 31 and 43) show where "shift every reachable value by w at once" turns an O(n · S) loop into n big-integer operations.

## 9.8 Modular arithmetic

Problems that say "return the answer modulo 10^9 + 7" want every intermediate value reduced, so numbers stay small and fast.

```python
MOD = 10**9 + 7
a, b = 10**18, 3 * 10**17
assert (a + b) % MOD == ((a % MOD) + (b % MOD)) % MOD
assert (a * b) % MOD == ((a % MOD) * (b % MOD)) % MOD
assert (a - b) % MOD == ((a % MOD) - (b % MOD)) % MOD          # Python's % is never negative here: no "+ MOD" fix needed
assert (5 - 7) % MOD == MOD - 2
inv3 = pow(3, MOD - 2, MOD)                                     # Fermat's little theorem: valid because MOD is prime
assert inv3 == pow(3, -1, MOD) and 3 * inv3 % MOD == 1          # pow(x, -1, m) works for any m coprime to x (3.8+)
assert 10 * pow(4, -1, MOD) % MOD == 10 * pow(4, MOD - 2, MOD) % MOD   # "10 / 4" in modular arithmetic
x = 1
for _ in range(1000):
    x = x * 123456789 % MOD                                     # reduce at every step: values stay below MOD**2 < 2**60
assert x == pow(123456789, 1000, MOD)
```

**Why reduce every step.** Values below `MOD` multiply to less than 2^60, which is a small integer for CPython and a machine word for PyPy (§1.5.1). Measured: `x = x * c % MOD` in a loop cost about 53 ns per step on CPython and 3.6 ns on PyPy.

The precomputed factorial and inverse-factorial tables that make `n choose k mod p` O(1) are taught on Day 36; their Python form is in the fold in §11.30.

**Traps (Part 9)**
- `bin()` of a negative number is not its two's-complement pattern (§9.1.1).
- `1 << n - 1` is `1 << (n - 1)` (§9.3).
- Python ints never overflow; 32-bit problems need explicit masks (§9.5).
- Building a huge exact number and reducing at the end; printing huge numbers (§9.6).
- `1e9 + 7` is a float (§1.8).
