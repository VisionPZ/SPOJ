# ARITH2 - Simple Arithmetics II (SPOJ)

<https://www.spoj.com/problems/ARITH2/>

## Problem

Evaluate pocket-calculator button sequences without operator precedence:
numbers and `+ - * /` are applied strictly left to right, `/` rounds down, all
intermediate results are non-negative and the sequence ends with `=`.

| item | bound |
|---|---|
| test cases T | first input line |
| values | fit in a signed 64-bit integer |
| division | never by zero, always non-negative |

Sample:

```
4

1 + 1 * 2 =

29 / 5 =

103 * 103 * 5 =

50 * 40 * 250 + 791 =
```

Output:

```
4
5
53045
500791
```

## Idea

Read one number, then alternate between an operator token and a number token
until the operator is `=`. Apply each operator immediately to one running
accumulator, which is exactly the calculator's left-to-right rule.

## Why It Works

1. A pocket calculator has a single accumulator, and each pressed operator acts
   on the displayed value, so folding left to right reproduces it.
2. `scanf("%1s")` returns one operator character and skips surrounding blanks,
   so spacing and blank lines do not matter.
3. 64-bit signed range holds every intermediate result, as the statement
   guarantees.
4. Integer division in C++ truncates toward zero, which equals floor for the
   guaranteed non-negative values.

| term | meaning |
|---|---|
| `value` | the running display |
| `op` | the next pressed operator |

## Code

```cpp
    char op[2];
    while (std::scanf("%1s", op) == 1 && op[0] != '=') {
      long long next;
      if (std::scanf("%lld", &next) != 1) return 0;
      if (op[0] == '+') value += next;
      else if (op[0] == '-') value -= next;
      else if (op[0] == '*') value *= next;
      else value /= next;
    }
```

```cpp
    long long value;
    if (std::scanf("%lld", &value) != 1) return 0;
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(tokens) | O(1) |
| all test cases | O(total tokens) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1) |
