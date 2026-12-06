# UJ — Uncle Jack (SPOJ)

<https://www.spoj.com/problems/UJ/>

## Problem

Each of D distinct CDs goes to exactly one of N nephews. Count the number of ways to give them all away.

Input has many lines. Each line holds two integers N and D: the number of nephews and the number of CDs. Input ends with a line containing `0 0`. For each line, output N^D on its own line.

| Item | Bound |
|---|---|
| N, number of nephews | 1 to 1000 |
| D, number of CDs | 0 to 2500 |
| Input cases | at least 1, terminated by `0 0` |
| Judge limits | 10 s, 1536 MB, 50000 B source |

Sample:

```
Input:
2 2
3 4
0 0

Output:
4
81
```

## Idea

Each CD picks one nephew independently. With N nephews and D CDs, the number of ways is N × N × ... × N (D times) = N^D.

When D is 0 there are no CDs to give, so exactly one way: everyone gets nothing. When both N and D are 0 the input ends.

The exponent N^D grows enormous: 1000^2500 has 7500 decimal digits. A big integer class with base-10^9 digits stores each number and computes the power through exponentiation by squaring.

## Why It Works

1. **Product rule for independent choices.** Each CD faces the same N options, and choices for different CDs do not affect each other. The total is the product of N repeated D times.
2. **Big integer arithmetic.** A digit in base 10^9 holds up to 999,999,999. Multiplying two base-10^9 numbers uses standard long multiplication: each pair of digits multiplies and carries into the next position. The result needs at most (digitsPerNumber1 + digitsPerNumber2) digits.
3. **Binary exponentiation.** Compute N^D by repeated squaring: N, N^2, N^4, ... combine the squares whose bit in D is set. This takes O(log D) multiplications instead of O(D).

Worked example, N = 3, D = 4:

| Step | Action | Value |
|---|---|---|
| Start | result = 1, base = 3, exp = 4 (binary 100) | |
| exp & 1 = 0 | skip multiply | |
| | square: base = 9, exp = 2 (binary 10) | |
| exp & 1 = 0 | skip multiply | |
| | square: base = 81, exp = 1 (binary 1) | |
| exp & 1 = 1 | result = 1 × 81 = 81 | |
| | square: base = 6561, exp = 0 | 3^4 = 81 |

## Code

```cpp
struct BigInt {
  std::vector<digit> parts;
```

A big integer storing digits in base 10^9. `parts[0]` is the least significant digit. `isZero()` checks whether the single digit is 0.

```cpp
  BigInt multiply(const BigInt &other) const {
    size_t na = parts.size(), nb = other.parts.size();
    std::vector<unsigned long long> temp(na + nb, 0);
    for (size_t i = 0; i < na; i++) {
      unsigned long long carry = 0;
      digit aVal = parts[i];
      for (size_t j = 0; j < nb; j++) {
        unsigned long long prod = temp[i + j] + static_cast<unsigned long long>(aVal) * other.parts[j] + carry;
        temp[i + j] = prod % base;
        carry = prod / base;
      }
      if (carry > 0) {
        temp[i + nb] += carry;
      }
    }
    while (temp.size() > 1 && temp.back() == 0) temp.pop_back();
    BigInt result;
    result.parts.resize(temp.size());
    for (size_t i = 0; i < temp.size(); i++) result.parts[i] = static_cast<digit>(temp[i]);
    return result;
  }
```

Standard long multiplication. Each digit of the left operand multiplies every digit of the right operand. `unsigned long long` (64-bit) holds the intermediate product since base = 10^9 and two such digits multiply to at most 10^18, well within 64-bit range.

```cpp
  BigInt powerSmall(int exp) const {
    BigInt result(1);
    BigInt baseVal = *this;
    while (exp > 0) {
      if (exp & 1) result = result.multiply(baseVal);
      baseVal = baseVal.multiply(baseVal);
      exp >>= 1;
    }
    return result;
  }
```

Exponentiation by squaring. Doubles the exponent each iteration, combining result with the current square when the bit is 1. At most 2 × log2(D) multiplications.

```cpp
  std::string toString() const {
    std::string result;
    for (int i = static_cast<int>(parts.size()) - 1; i >= 0; i--) {
      char buf[12];
      if (i == static_cast<int>(parts.size()) - 1)
        std::snprintf(buf, sizeof(buf), "%u", parts[i]);
      else
        std::snprintf(buf, sizeof(buf), "%09u", parts[i]);
      result.append(buf);
    }
    return result;
  }
```

Prints the most significant digit without leading zeros, then every following digit padded to 9 digit positions.

```cpp
  int n = nextInt(inputData, scanPos);
  int d = nextInt(inputData, scanPos);
  if (n < 0 || d < 0) break;
  if (n == 0 && d == 0) break;
  if (d == 0) {
    appendBigInt(outBuf, BigInt(1));
  } else {
    BigInt baseVal(static_cast<unsigned long long>(n));
    BigInt result = baseVal.powerSmall(d);
    appendBigInt(outBuf, result);
  }
```

Main loop: read each (N, D) pair until `0 0`. When D is 0, output 1 directly. Otherwise compute N^D and append the result to the output buffer.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | O(total input size) | O(input size for buffer) |
| Power computation | O(D × (log N)^2) per case | O(number of digits in result) |
| Total output | O(total output size) | O(flush block size, 128 KiB) |

Overall: O(totalDigits) time and space. The number of output digits reaches 7500 for 1000^2500. Binary exponentiation multiplies log2(D) ≈ 12 times for D = 2500, each multiplication on growing digit vectors. The naive loop (multiply by N, D times) would need 2500 multiplications instead of 12.