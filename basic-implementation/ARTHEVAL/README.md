# ARTHEVAL - Arithmetic Evaluation (SPOJ)

<https://www.spoj.com/problems/ARTHEVAL/>

## Problem

Evaluate a parenthesized expression of single-digit positive integers with the operators `+`, `-`, `*`. There is no operator precedence: inside one parenthesis level the operations are applied strictly left to right, and only parentheses change the order. Every intermediate value has absolute value at most 1000000000.

| item | bound |
|---|---|
| operands | one digit, 1 to 9 |
| operators | `+`, `-`, `*` |
| intermediate value | abs at most 1000000000 |
| time limit | 1 s |

Sample:

```
1*2+1
```

Output:

```
3
```

## Idea

Track one frame per open parenthesis level. A frame holds the running value of its level and the operator waiting for the next operand. A digit is folded into the running value immediately, so `1+2*3` becomes `(1+2)*3 = 9` instead of `7`. `(` pushes a fresh frame, `)` pops it and folds its value into the enclosing frame. Nothing is ever reordered, which is exactly the left-to-right rule.

## Why It Works

1. At any moment the top frame is the innermost unclosed level, so a digit or operator always belongs there.
2. Folding each operand as soon as it is read means every operator is applied before the next one is seen, which is left-to-right evaluation.
3. A `)` closes the level: its whole value is one operand of the enclosing level, so folding it there preserves the parenthesized grouping.
4. No precedence table exists anywhere in the code, so multiplication cannot jump ahead of addition.
5. Values stay within the statement bound at each fold, and `long long` holds every legal intermediate with room to spare.

## Code

The fold of a digit into the current frame:

```cpp
    long long digit = token - '0';
    switch (frame.pending) {
      case '+': frame.value += digit; break;
      case '-': frame.value -= digit; break;
      case '*': frame.value *= digit; break;
      default: frame.value = digit; break;
    }
```

Closing a parenthesis folds the inner value into the enclosing frame:

```cpp
    if (token == ')') {
      Frame inner = stack.back();
      stack.pop_back();
      Frame &outer = stack.back();
      switch (outer.pending) {
        case '+': outer.value += inner.value; break;
        case '-': outer.value -= inner.value; break;
        case '*': outer.value *= inner.value; break;
        default: outer.value = inner.value; break;
      }
```

Input is read character by character, so the expression length is not bounded by a fixed buffer:

```cpp
  while ((ch = std::getchar()) != EOF) {
```

## Complexity

| phase | time | space |
|---|---|---|
| one expression | O(n) | O(d) |

| measure | Big O |
|---|---|
| time | linear in the expression length |
| space | one frame per open parenthesis |

`n` is the expression length and `d` the maximum parenthesis depth.
