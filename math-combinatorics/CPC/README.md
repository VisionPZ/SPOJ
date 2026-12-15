# CPC - Car Plates Competition (SPOJ)

<https://www.spoj.com/problems/CPC/>

## Problem

Plates are seven characters: the old scheme is three letters followed by four digits, running from `AAA0000` to `ZZZ9999`; the new scheme is five letters followed by two digits, but its printer cannot write `A`, `C`, `M`, `I` or `P`, so it runs from `BBBBB00` to `ZZZZZ99` right after the old scheme. Martin sends a legal plate `SM`, Isa answers with a random seven-character string `SI` (first three characters letters, last two digits, fourth and fifth letter or digit), and a confidence number `C`. Isa wins only when `SI` is a legal plate, strictly newer than `SM`, and at most `C` plates newer. Input ends with `* * 0`.

| item | bound |
|---|---|
| C | 1 to 10^9 |
| test cases | until the `* * 0` terminator |

Sample:

```
ABC1234 ABC1240 6
ABC1234 ABC1234 6
ACM5932 ADM5933 260000
BBBBB23 BBBBC23 100
BBBBB23 BBBBD00 77
ZZZ9997 ZZZ9999 1
ZZZ9998 BBBBB01 3
ZZZZZ95 ZZZZZ99 10
BBBBB23 BBBBB22 5
* * 0
```

Output:

```
Y
N
N
N
Y
N
Y
Y
N
```

## Idea

Give every legal plate its position in the assignment sequence and compare positions. The old scheme is a mixed-radix number: three base-26 letter digits followed by four base-10 digits, so its rank is `letters * 10000 + digits` with range `[0, 175760000)`. The new scheme continues at `26^3 * 10^4`: five base-21 digits over the printable alphabet `BDEFGHJKLNOQRSTUVWXYZ` followed by two base-10 digits. The sample confirms this alphabet and the weights: `BBBBD00` is exactly 77 plates after `BBBBB23`, and `BBBBC23` is rejected because `C` is not printable. A string is legal when characters four to seven are all digits (old scheme) or its first five letters are printable and its last two characters are digits (new scheme). Isa wins exactly when her plate is legal and `0 < rank(SI) - rank(SM) <= C`.

## Why It Works

1. Plates are handed out sequentially, and sequential order of a fixed-width mixed-radix representation is exactly numeric order of that representation, so comparing ranks compares plates.
2. The old scheme occupies ranks `[0, 26^3 * 10^4)` and the new scheme starts at that offset, so ranks are contiguous across the scheme boundary.
3. The two schemes cannot both match one string: the old scheme needs a digit in position four, the new scheme needs a printable letter there, so legality partitions cleanly.
4. `rank(SI) - rank(SM)` is the number of plates between the two, so `0 < difference <= C` is precisely "newer, but not more than C newer".
5. Ranks stay below `26^3 * 10^4 + 21^5 * 100 = 584170100`, so 64-bit integers hold every index and every difference.

| term | meaning |
|---|---|
| `175760000LL` | first rank of the new scheme, `26^3 * 10^4` |
| `ALLOWED` | printable new-scheme letters, base 21 |
| `difference` | plates between Isa's and Martin's |

## Code

```cpp
  for (int i = 0; i < 5; i++) value = value * 21 + allowedRank(plate[i]);
  long long digits = (plate[5] - '0') * 10 + (plate[6] - '0');
  return 175760000LL + value * 100 + digits;
```

```cpp
  bool digitsOnly = true;
  for (int i = 3; i < 7; i++) {
    if (!isDigit(plate[i])) digitsOnly = false;
  }
  if (digitsOnly) return true;
  for (int i = 0; i < 5; i++) {
    if (allowedRank(plate[i]) < 0) return false;
  }
```

```cpp
    long long difference = plateIndex(isa) - plateIndex(martin);
    std::printf("%s\n", difference > 0 && difference <= confidence ? "Y" : "N");
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(1) | O(1) |
| whole input of L lines | O(L) | O(1) |

| measure | Big O |
|---|---|
| time | O(L) |
| space | O(1) |
