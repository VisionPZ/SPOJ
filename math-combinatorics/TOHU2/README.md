# TOHU2 - Tohu again (SPOJ)

<https://www.spoj.com/problems/TOHU2/>

## Problem

Tohu picks a two-digit number, subtracts the sum of its digits and looks up the symbol at that position in a table of 99 cells. Ksjuchi claims to read his thought and must name that symbol. Given T tables, each written as 99 lines `i ch` with `i = 1..99` and `ch` a letter, print `YES` when Ksjuchi can determine the symbol uniquely, else `NO`.

| item | bound |
|---|---|
| tests T | up to 1000 |
| cells per table | 99 |
| index i | 1 to 99 |
| source limit | 10000 B |
| time limit | 1 s |

Sample input starts with `1` and the lines `1 k`, `2 q`, ... `99 w`; the sample output is:

```
NO
```

## Idea

For a two-digit number `10a + b`, subtracting the digit sum gives `10a + b - a - b = 9a`. Tohu can only land on the nine multiples of 9 from 9 to 81, so Ksjuchi is certain exactly when those nine cells hold the same letter. Each cell is stored by its index `i`, not by line order.

## Why It Works

1. Every two-digit number is `10a + b` with `a` in 1..9 and `b` in 0..9, and the subtraction yields exactly `9a`.
2. As `a` runs over 1..9 the reachable positions are 9, 18, ..., 81; every other cell is unreachable.
3. If the nine reachable cells agree, every possible number shows the same symbol, so the answer is forced.
4. If two of them differ, both corresponding numbers are legal picks, so no single symbol is forced and the answer is `NO`.

| term | meaning |
|---|---|
| `table` | symbol stored at each index 1..99 |
| `multiple` | `9a`, the position Tohu concentrates on |

## Code

```cpp
      if (std::scanf("%d %c", &index, &symbol) != 2) return 0;
      if (index >= 1 && index <= 99) table[index] = symbol;
```

```cpp
    for (int multiple = 9; multiple <= 81; multiple += 9) {
      if (table[multiple] != table[9]) same = false;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one table | O(99) | O(99) |
| all tables | O(99 T) | O(99) |

| measure | Big O |
|---|---|
| time | linear in T with 99 fixed |
| space | O(1) |
