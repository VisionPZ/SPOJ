# MINSTACK - Minimum Stack (SPOJ)

<https://www.spoj.com/problems/MINSTACK/>

## Problem

A stack receives N operations (N up to 10^6): `PUSH V` with 1 <= V <= 10^9, `POP`, and `MIN`. `MIN` prints the smallest value currently on the stack, and `MIN` or `POP` on an empty stack prints `EMPTY`.

| item | bound |
|---|---|
| operations N | up to 1000000 |
| pushed value V | 1 to 1000000000 |

Sample:

```
11
PUSH 5
PUSH 7
PUSH 3
PUSH 8
PUSH 10
MIN
POP
POP
MIN
POP
MIN
```

Output:

```
3
3
5
```

## Idea

Keep two parallel stacks: the pushed values and the minimum of the stack at that depth. A push appends `min(V, previous minimum)`, a pop removes one entry from both, so the current minimum is always the top of the second stack.

## Why It Works

1. The minimum at depth d is the minimum of the values at depths 1..d.
2. Pushing V at depth d gives `min(minimum at d-1, V)`, recorded next to V.
3. Popping returns to depth d-1, so the earlier minimum is restored exactly.
4. Depth 0 is handled separately, printing `EMPTY` for both `MIN` and `POP`.

| term | meaning |
|---|---|
| `depth` | number of gifts currently stacked |
| `minima[depth - 1]` | smallest gift on the stack |

## Code

```cpp
      minima[depth] = depth == 0 || value < minima[depth - 1] ? value : minima[depth - 1];
```

```cpp
    } else if (operation[0] == 'P') {
      if (depth == 0) {
        output += "EMPTY\n";
      } else {
        depth--;
      }
```

```cpp
      output += std::to_string(minima[depth - 1]);
```

## Complexity

| phase | time | space |
|---|---|---|
| one operation | O(1) | O(1) |
| whole input | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | linear in the number of operations |
| space | O(N) for the two parallel stacks |
