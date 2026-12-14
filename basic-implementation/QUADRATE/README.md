# QUADRATE - Quadratic Equation (SPOJ)

<https://www.spoj.com/problems/QUADRATE/>

## Problem

Each test case is a quadratic equation written as a text expression `a*x*x + b*x + c = 0`. Coefficients can be implicit (`x*x` means `1*x*x`), zero terms can be absent, and spaces or tabs can appear between tokens. For every equation, report whether its roots are equal, imaginary, or real and distinct.

| item | bound |
|---|---|
| cases T | up to 10 |
| a | 1 to 999 |
| b, c | -10000 to 10000 |

Sample:

```
2
x*x-2*x+1=0
2*x*x+5*x-3=0
```

Output:

```
Equal roots.
Distinct real roots.
```

## Idea

Remove whitespace, cut the line at `=`, and scan the left side term by term. A term starts with an optional sign, then optional digits (absent means coefficient 1), then a body whose number of `x` characters is the power. Accumulate each term into the coefficient of x², x¹ or x⁰. The sign of the discriminant `b*b - 4*a*c` then names the root nature.

## Why It Works

1. The statement guarantees every left side is a sum of terms with at most two `x` factors, so a term maps to exactly one of a, b, c.
2. Counting `x` characters instead of matching fixed text handles `x*x`, `2*x*x`, `-3*x`, `+7` and any spacing in one pass.
3. For a quadratic with a > 0, a positive discriminant gives two distinct real roots, zero gives a repeated root, and a negative discriminant gives a conjugate imaginary pair.
4. The bounds keep `b*b` and `4*a*c` far below 2^63, so 64-bit integers are exact.

| term | meaning |
|---|---|
| `coefficient[2]` | a, the x² coefficient |
| `coefficient[1]` | b, the x coefficient |
| `coefficient[0]` | c, the constant |
| `discriminant` | `b*b - 4*a*c` |

## Code

```cpp
      long long value = 0;
      bool hasDigits = false;
      while (position < left.size() && left[position] >= '0' && left[position] <= '9') {
        value = value * 10 + (left[position] - '0');
        hasDigits = true;
        position++;
      }
      if (!hasDigits) value = 1;
      int power = 0;
      while (position < left.size() && left[position] != '+' && left[position] != '-') {
        if (left[position] == 'x' || left[position] == 'X') power++;
        position++;
      }
      coefficient[power] += sign * value;
```

```cpp
    long long discriminant =
        coefficient[1] * coefficient[1] - 4 * coefficient[2] * coefficient[0];
    if (discriminant == 0) {
      std::printf("Equal roots.\n");
    } else if (discriminant < 0) {
      std::printf("Imaginary roots.\n");
    } else {
      std::printf("Distinct real roots.\n");
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one equation | O(length of the line) | O(1) |
| whole input | O(total input size) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1) |
