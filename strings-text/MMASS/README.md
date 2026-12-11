# MMASS - Mass of Molecule (SPOJ)

<https://www.spoj.com/problems/MMASS/>

## Problem

A chemical formula over `H`, `C`, `O`, parentheses and digits `2`-`9`: a digit repeats the atom or group before it, groups nest. Report the total mass with H=1, C=12, O=16.

| item | bound |
|---|---|
| formula length | at most 100 |
| atom masses | H 1, C 12, O 16 |
| result | at most 10000 |

Sample:

```
CH(CO2H)3
```

Output:

```
148
```

## Idea

Scan left to right with a stack of partial masses. An atom pushes `mass * digit` (digit defaults to 1); `(` pushes a marker `-1`; `)` sums the entries above the nearest marker, drops the marker, applies an optional digit to the whole group and pushes the group total. The answer is the sum left on the stack.

## Why It Works

1. Every atom push contributes exactly its own mass times the digit written directly after it.
2. A marker separates one group's contents from everything outside it, so at `)` the entries popped are exactly that group's atoms and inner groups.
3. A digit after `)` belongs to the whole group, so it multiplies the group sum, not the last atom; nested groups are already collapsed to single numbers when the outer `)` is read.
4. After the last character the stack holds only group totals, and their sum is the molecule mass.

## Code

```cpp
        } else if (symbol == ')') {
            int group = 0;
            while (stack[top - 1] != -1) {
                group += stack[--top];
            }
            --top;
            int multiplier = 1;
            if (formula[index + 1] >= '2' && formula[index + 1] <= '9') {
                multiplier = formula[index + 1] - '0';
                ++index;
            }
            stack[top++] = group * multiplier;
```

```cpp
    int total = 0;
    while (top > 0) {
        total += stack[--top];
    }
    std::printf("%d\n", total);
```

## Complexity

| phase | time | space |
|---|---|---|
| one formula of length n | O(n) | O(n) |

| measure | Big O |
|---|---|
| time | linear in the formula |
| space | O(n) stack, n at most 100 |
