# Python fluency, Part 5: strings, characters, bytes, regular expressions, formatting

> **Before you read.** Why is building a string with `s += c` in a loop a problem (and on PyPy a catastrophe)? What is `"a  b".split(" ")`? What does `b"abc"[0]` return?

Strings are immutable sequences of Unicode characters. There is no separate character type: a character is a string of length 1. Every "change" builds a new string.

## 5.1 Creating, indexing, slicing

```python
s = "hello"
t = 'it\'s'                                      # single or double quotes; backslash escapes
assert t == "it's"
raw = r"\d+"                                     # raw string: backslashes kept (regular expressions)
assert len(raw) == 3
multi = """two
lines"""
assert "\n" in multi
assert s[0] == "h" and s[-1] == "o" and s[1:3] == "el" and s[::-1] == "olleh"
assert s[10:] == ""                              # slices never raise
try:
    s[0] = "H"
except TypeError:
    pass                                         # immutable
s2 = "H" + s[1:]                                 # make a new string instead
assert s2 == "Hello"
assert len(s) == 5 and "ell" in s and "z" not in s
assert "ab" * 3 == "ababab" and "a" + "b" == "ab"
assert "racecar" == "racecar"[::-1]              # palindrome check: s == s[::-1]
assert s != s[::-1]
assert "apple" < "banana" and "Zebra" < "apple"  # compares by character code: uppercase first
assert "app" < "apple"                           # a prefix sorts first
```

**Interning.** CPython keeps one shared copy of some strings (identifiers, short literals), so `"abc" is "abc"` may be true; strings built at run time usually are not shared. As with numbers, compare strings with `==`, never `is` (§3.2). `sys.intern(s)` forces sharing; you will not need it.

## 5.2 Building strings efficiently

[Likely] `s += c` in a loop is O(n²) in the worst case, because each step may copy the whole string. CPython sometimes extends in place when nothing else references the string, so it is often fast in practice, but you cannot rely on it. The guaranteed O(n) way is to collect pieces in a list and join once.

```python
parts = []
for i in range(5):
    parts.append(str(i))
s = "".join(parts)                               # join takes an iterable of STRINGS
assert s == "01234"
assert ",".join(["a", "b", "c"]) == "a,b,c"
assert " ".join(map(str, [1, 2, 3])) == "1 2 3"  # numbers must be converted first
try:
    "".join([1, 2])
except TypeError:
    pass
chars = list("abc")                              # edit as a list, join at the end
chars[1] = "X"
assert "".join(chars) == "aXc"
assert "".join(reversed("abc")) == "cba"
```

**Measured, per `+=` of one character, building a 10^6-character string:** CPython 3.14 about 40 ns (it extends the string in place when nothing else refers to it), PyPy 3.11 about **61,500 ns**: PyPy copies the whole string every time, so the loop is quadratic and took about a minute. `"".join(parts)` cost about 25 ns per piece on both. On any judge that might run PyPy, never build a long string with `+=`.

## 5.3 Every method you will use

```python
s = "  Hello, World  "
assert s.strip() == "Hello, World"               # both ends; lstrip / rstrip for one end
assert "xxhixx".strip("x") == "hi"               # strip a set of characters
assert s.lower().strip() == "hello, world" and "abc".upper() == "ABC"

assert "a b  c".split() == ["a", "b", "c"]       # no argument: split on runs of whitespace, drop empties
assert "a b  c".split(" ") == ["a", "b", "", "c"]   # with " ": every single space splits, empties kept
assert " a".split(" ") == ["", "a"]
assert "a,b,,c".split(",") == ["a", "b", "", "c"]
assert "k=v=w".split("=", 1) == ["k", "v=w"]     # at most one split
assert "a\nb\n".splitlines() == ["a", "b"]
assert "".split() == [] and "".split(",") == [""]

assert "banana".find("an") == 1 and "banana".find("z") == -1      # -1 when missing
assert "banana".rfind("an") == 3
try:
    "banana".index("z")                          # index raises instead
except ValueError:
    pass
assert "banana".count("a") == 3
assert "aaaa".count("aa") == 2                   # non-overlapping matches only
assert "banana".replace("a", "o") == "bonono"
assert "banana".replace("a", "o", 1) == "bonana" # at most one replacement
assert "banana".startswith("ban") and "banana".endswith("na")
assert "banana".startswith(("x", "b"))           # a tuple of options

assert "abc".isalpha() and "123".isdigit() and "a1".isalnum() and " \t".isspace()
assert not "-5".isdigit()                        # the sign is not a digit: parse "-5" with int()
assert "A".isupper() and "a".islower()
assert "ab".zfill(4) == "00ab" and "7".rjust(3, "0") == "007" and "ab".ljust(4, ".") == "ab.."
assert "hello world".title() == "Hello World" and "aBc".swapcase() == "AbC"
```

### 5.3.1 More methods

```python
assert "key=value=x".partition("=") == ("key", "=", "value=x")      # split once, keep the separator
assert "key=value=x".rpartition("=") == ("key=value", "=", "x")
assert "no-sep".partition("=") == ("no-sep", "", "")
assert "a,b,c".rsplit(",", 1) == ["a,b", "c"]                       # split from the right, at most once
assert "test_case.py".removesuffix(".py") == "test_case"            # 3.9+
assert "prefix_x".removeprefix("prefix_") == "x"                    # 3.9+ (strip("prefix_") would strip CHARACTERS)
assert "xxabcxx".strip("x") == "abc"
assert "prefix_x".strip("prefix_") == ""                             # strip takes a SET of characters: even the final x goes
assert "Straße".casefold() == "strasse" and "Straße".lower() == "straße"   # casefold: aggressive lowercasing
assert "ab".center(6, "*") == "**ab**"
table = str.maketrans("abc", "xyz", "!")                            # map a->x, b->y, c->z, delete "!"
assert "a!b!c".translate(table) == "xyz"
assert "banana".find("an", 2) == 3 and "banana".count("a", 2) == 2  # start positions
assert "Hello".swapcase() == "hELLO"
assert ",".join(str(i) for i in range(3)) == "0,1,2"                # join accepts a generator
assert "a-b_c".replace("-", " ").replace("_", " ").split() == ["a", "b", "c"]
```

### 5.3.2 `isdigit`, `isdecimal`, `isnumeric`

```python
assert "123".isdecimal() and "123".isdigit() and "123".isnumeric()
assert "²".isdigit() and not "²".isdecimal()                         # superscript two: a digit, not a decimal
assert "½".isnumeric() and not "½".isdigit()
try:
    int("²")
except ValueError:
    pass                                                             # isdigit() said yes, int() says no
assert "-5".lstrip("-").isdecimal()                                  # signs are never digits
def is_int(tok):
    try:
        int(tok)
        return True
    except ValueError:
        return False
assert is_int("-5") and is_int("+7") and not is_int("5.0") and not is_int("")
```

For parsing tokens such as those of Evaluate Reverse Polish Notation (150), either try `int()` or test against the operator set; `isdigit()` alone rejects negative numbers.

## 5.4 Characters, codes and Unicode

```python
assert ord("a") == 97 and ord("A") == 65 and ord("0") == 48
assert chr(97) == "a" and chr(ord("a") + 2) == "c"
assert ord("d") - ord("a") == 3                  # letter to 0..25

counts = [0] * 26                                # fixed-size count array for lowercase letters
for ch in "banana":
    counts[ord(ch) - ord("a")] += 1
assert counts[0] == 3 and counts[1] == 1 and counts[13] == 2
groups = {tuple(counts): ["banana"]}             # a tuple of counts is a hashable anagram key (O(k))
assert len(next(iter(groups))) == 26             # a list of counts could not be a key

import string
assert string.ascii_lowercase == "abcdefghijklmnopqrstuvwxyz"
assert string.ascii_uppercase[0] == "A" and string.digits == "0123456789"
assert len(string.ascii_letters) == 52

assert "".join(sorted("listen")) == "".join(sorted("silent"))   # another anagram key (O(k log k))

c = "7"
assert int(c) == 7 and ord(c) - ord("0") == 7    # digit character to its value
assert str(7) == "7" and chr(ord("0") + 7) == "7"
```

### 5.4.1 Unicode in one paragraph

[Certain] A Python `str` is a sequence of Unicode code points; `len` counts code points, `ord` gives a code point's number, `chr` goes back. ASCII letters and digits are code points 0 to 127, so every trick of the form `ord(c) - ord("a")` works for them. Accented letters can be one code point or two (a base letter plus a combining mark), which changes `len`. Contest inputs are almost always ASCII.

```python
assert ord("€") == 8364 and chr(8364) == "€"
assert len("é") == 1 and len("e\u0301") == 2      # the same-looking letter, one or two code points
assert len("€".encode("utf-8")) == 3              # three bytes in UTF-8
assert "A" < "a" < "é"                            # comparison is by code point
```

## 5.5 Formatting

```python
x, n, name = 3.14159, 42, "ann"
assert f"{name} has {n}" == "ann has 42"
assert f"{x:.2f}" == "3.14"                      # 2 decimal places
assert f"{n:5d}" == "   42" and f"{n:<5d}|" == "42   |" and f"{n:05d}" == "00042"
assert f"{n:b}" == "101010" and f"{n:08b}" == "00101010"   # binary, zero-padded to 8
assert f"{255:x}" == "ff" and f"{255:X}" == "FF" and f"{8:o}" == "10"
assert f"{1234567:,}" == "1,234,567"
assert f"{n=}" == "n=42"                         # 3.8+: name and value, for debugging
assert f"{name!r}" == "'ann'"                    # repr: shows the quotes
assert format(5, "b") == "101" and format(5, "04b") == "0101"
assert "{} and {}".format(1, 2) == "1 and 2"
assert str(1.0) == "1.0" and str(None) == "None" and str([1, 2]) == "[1, 2]"
```

### 5.5.1 The format-spec mini-language

`f"{value:[fill][align][sign][width][,|_][.precision][type]}"`

```python
x, n, w = 3.14159, 42, 8
assert f"{n:>6}" == "    42" and f"{n:<6}|" == "42    |" and f"{n:^6}" == "  42  "   # align right, left, centre
assert f"{n:*^8}" == "***42***"                   # fill character before the alignment
assert f"{n:+d}" == "+42" and f"{-n:+d}" == "-42" # always show the sign
assert f"{n:{w}d}" == "      42"                  # width taken from a variable (nested braces)
assert f"{x:.3f}" == "3.142" and f"{x:.2e}" == "3.14e+00" and f"{0.5:.0%}" == "50%"
assert f"{1234567:_}" == "1_234_567" and f"{255:#x}" == "0xff" and f"{5:#b}" == "0b101"
assert f"{1e-7:g}" == "1e-07" and f"{2.0:g}" == "2"
assert f"{'abc':.2}" == "ab"                      # precision on a string truncates it
assert "{0}-{1}-{0}".format("a", "b") == "a-b-a"
```

Contest output of floats usually wants a fixed number of decimals: `f"{ans:.9f}"`, or `print(ans)` when the judge accepts any precision within tolerance (`repr` of a float prints the shortest string that round-trips).

## 5.6 Strings and numbers

```python
assert str(-123)[::-1] == "321-"                 # reverse digits: handle the sign yourself
n = -123
r = int(str(abs(n))[::-1]) * (1 if n >= 0 else -1)
assert r == -321
assert int("0012") == 12 and str(int("0012")) == "12"   # leading zeros vanish
assert bin(10) == "0b1010" and bin(10)[2:] == "1010" and int("1010", 2) == 10
a, b = "11", "1"                                 # Add Binary (67): Python can just convert
assert bin(int(a, 2) + int(b, 2))[2:] == "100"
```

## 5.7 `bytes` and `bytearray`

Fast competitive-programming input reads raw bytes (`sys.stdin.buffer`, §13.2), so you will meet `bytes`: an immutable sequence of integers 0 to 255, written `b"..."`.

```python
b = b"12 -3\n"
assert b[0] == 49 and b[0:2] == b"12"            # indexing gives an int; slicing gives bytes
assert b.split() == [b"12", b"-3"]                # split works the same way
assert [int(t) for t in b.split()] == [12, -3]    # int() accepts bytes directly
assert b.decode() == "12 -3\n" and "é".encode() == b"\xc3\xa9"
assert (b"a" == "a") is False                     # bytes never equal str
row = b"#.#"
assert [c == ord("#") for c in row] == [True, False, True]   # compare with ord(), or decode first
assert row.decode() == "#.#" and list(row.decode()) == ["#", ".", "#"]
mutable = bytearray(b"abc")
mutable[0] = ord("z")
assert mutable == b"zbc"
```

## 5.8 Regular expressions (`re`)

Regular expressions are rarely the intended tool in algorithm problems, but they make input parsing and validation short.

```python
import re

s = "x=-12, y=7; z=300"
assert re.findall(r"-?\d+", s) == ["-12", "7", "300"]          # every integer in a string
assert list(map(int, re.findall(r"-?\d+", s))) == [-12, 7, 300]
assert re.split(r"[,;]\s*", s) == ["x=-12", "y=7", "z=300"]      # split on several separators
assert re.sub(r"\d", "#", "a1b22") == "a#b##"
m = re.match(r"(\w+)=(-?\d+)", s)                               # match: only at the start
assert m and m.group(1) == "x" and m.group(2) == "-12" and m.groups() == ("x", "-12")
assert re.search(r"y=(\d+)", s).group(1) == "7"                 # search: anywhere
assert re.fullmatch(r"[+-]?\d+", "-42") and not re.fullmatch(r"[+-]?\d+", "4 2")   # the whole string
assert [m.start() for m in re.finditer("ana", "banana")] == [1]  # non-overlapping, like str.count
assert [m.start() for m in re.finditer("(?=ana)", "banana")] == [1, 3]   # a lookahead finds overlapping ones
word = re.compile(r"[a-z]+", re.IGNORECASE)                     # compile once, reuse
assert word.findall("Hi there, 42 times") == ["Hi", "there", "times"]
assert re.match(r"a.*?b", "a1b2b").group() == "a1b" and re.match(r"a.*b", "a1b2b").group() == "a1b2b"   # lazy vs greedy
```

The pieces: `\d` digit, `\w` letter/digit/underscore, `\s` whitespace, `.` any character but newline, `[...]` a set, `[^...]` not in the set, `*` `+` `?` repeat (add `?` for lazy), `{m,n}` counts, `^` `$` anchors, `( )` a group, `|` alternatives, `(?=...)` lookahead. Always write patterns as raw strings (`r"..."`) so backslashes reach `re` untouched. [Certain] Some patterns with nested repetition can take exponential time on unlucky input; never use a regex where a linear scan is the intended solution.

## 5.9 Cost of string operations

| Operation | Cost |
|---|---|
| `s[i]`, `len(s)` | O(1) |
| `s[i:j]` | O(j - i), a copy |
| `s + t` | O(len(s) + len(t)), a new string |
| `"".join(parts)` | O(total length) |
| `s == t` | O(min length) in the worst case |
| `t in s`, `s.find(t)`, `s.count(t)`, `s.replace(...)` | [Likely] close to O(len(s)) on typical inputs; worst cases exist, so for string-matching problems (Day 37) do not lean on `in` to make your solution linear |
| `s.split()`, `s.strip()`, `s.lower()` | O(len(s)) |
| `hash(s)` | O(len(s)) the first time, then cached [Certain for CPython] |
| `sorted(s)` | O(k log k) |

**Traps (§5)**
- `s.split(" ")` keeps empty strings between double spaces; `s.split()` does not.
- `"-5".isdigit()` is False.
- `s.count("aa")` does not count overlaps.
- `sorted(s)` returns a list.
- `"".join` needs strings: map numbers through `str` first.
- Strings are compared by character code, so `"Z" < "a"` and `"10" < "9"`.

```python
assert "10" < "9"                                # string comparison, not numeric
assert sorted(["10", "9", "100"]) == ["10", "100", "9"]
assert sorted(["10", "9", "100"], key=int) == ["9", "10", "100"]
```

**Traps (Part 5)**
- `s += c` in a loop on PyPy: quadratic (§5.2).
- `strip("abc")` removes a set of characters, not a prefix: use `removeprefix` (§5.3.1).
- `isdigit()` accepts superscripts and rejects signs (§5.3.2).
- Indexing `bytes` gives integers (§5.7).
- `re.match` only matches at the start; `re.fullmatch` checks the whole string (§5.8).
