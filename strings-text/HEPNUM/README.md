# HEPNUM - Heptadecimal Numbers (SPOJ)

<https://www.spoj.com/problems/HEPNUM/>

## Problem

Compare two numbers written in base 17, digits `0-9` and `A-G`, with any number of leading zeros. Each line holds one pair of non-empty strings of at most 100000 digits; the line `* *` ends the input.

| item | bound |
|---|---|
| digits per number | 1 to 100000 |
| alphabet | `0123456789ABCDEFG` |
| terminator | `* *` |
| output | `<`, `>` or `=` per pair |

Sample:

```
006F B3B
0000 0
* *
```

Output:

```
<
=
```

## Idea

Drop the leading zeros, keeping one digit, so every value gets one canonical representation. Two canonical numbers compare by length first, then lexicographically: the ASCII order of the digit characters is exactly the base-17 order of their values.

## Why It Works

1. Leading zeros never change a value, so `0000`, `00` and `0` all canonicalize to `0` and a pair is equal exactly when its canonical strings are equal.
2. In ASCII, `'0'..'9'` are `0x30..0x39` and `'A'..'G'` are `0x41..0x47`, so character order matches digit values `0..16`; for equal-length canonical strings lexicographic order is numeric order.
3. A canonical number has a non-zero first digit, so the one with more digits is the larger value.
4. Each pair is decided in one pass over its digits, and the terminator is the only token containing `*`.

## Code

```cpp
const char* skip_zeros(const char* text, std::size_t& length) {
    length = std::strlen(text);
    while (length > 1 && text[0] == '0') {
        ++text;
        --length;
    }
    return text;
}
```

```cpp
    if (first_length != second_length) {
        return first_length < second_length ? '<' : '>';
    }
    const int order = std::memcmp(left, right, first_length);
```

## Complexity

| phase | time | space |
|---|---|---|
| one pair | O(digits) | O(1) beyond the input buffers |

| measure | Big O |
|---|---|
| time | linear in the input length |
| space | O(1) |
