# POCALC1 — Ancient Pocket Calculator (SPOJ)

Source: https://www.spoj.com/problems/POCALC1/

## Problem

Each test case gives one line of bracketed calculator keystrokes that ends with `[=]`.
The simulator processes digits `0` to `9`, decimal point `.`, operators `+`, `-`, `x`, `:`, equal sign `=`, and clear `C`.
It evaluates operations strictly from left to right without operator precedence and prints a 10-character right-aligned display.

Consecutive operator keys (including `[=]`) overwrite one another so only the last operator stays active.
Each entered number keeps at most 8 digits, ignores leading zeros before `.`, and starts `0.` when `.` starts an entry.

The output shows 8 digits with a mandatory decimal point and uses scientific notation outside display range.
Values up to `10^-100` clamp to `0.`, while division by zero or rounded magnitude `>= 10^100` latches `Error.` until `[C]`.

## Idea

Store the accumulator in base `10^9` fixed-point decimal using 29 limbs (`16` fractional, `13` integer).
Because every typed operand has at most 8 digits, its scaled integer value fits in a single `uint64` below `10^8`.
Each calculator operation reduces to a linear 29-limb pass with no arbitrary-precision multiplication or long division.

A small state machine tracks `acc`, pending `op`, `entering`, `hasDot`, `digits`, `scale`, `curVal`, and `hasErr`.
Each keystroke updates the state machine directly, and `[C]` resets all fields even after an error.
The formatter extracts decimal digits directly from the limbs, applies half-up rounding, strips trailing fractional zeros, and right-aligns to width 10.

## Why It Works

Base `10^9` fixed-point spans `10^-144` to `10^117`, so values between `10^-100` and `10^100` never suffer binary rounding drift.
Intermediate multiplication by a typed operand reaches at most `10^108`, which stays inside the 13 integer limbs before bounds checking.
Keeping 16 fractional limbs provides 44 decimal guard digits below `10^-100`, preventing truncation error during chained divisions.

For `op` in `+` or `-`, the operand maps into limbs `15` and `16` via `curVal * 10^(9 + scale)`.
For `x`, `acc` multiplies by `curVal` and divides by `10^(-scale)`; for `:`, `acc` multiplies by `10^(-scale)` and divides by `curVal`.
After every operation, `checkBounds` clamps `|acc| <= 10^-100` to zero and rejects `|acc| >= 9.99995 * 10^99` so interim rounded overflow latches `Error.`.

## Code

The full Nim solution lives in `solution.nim`.
The core arithmetic helper handles one 8-digit operand per call and enforces bounds after each step.

```nim
proc applyOp(acc: var Dec; op: char; val: uint64; scale: int): bool =
  if op == '+':
    addSigned(acc, smallDec(val, scale, false))
  elif op == '-':
    addSigned(acc, smallDec(val, scale, true))
  elif op == 'x':
    if val == 0'u64 or isZero(acc):
      zeroDec(acc)
      return true
    mulSmall(acc, val)
    if scale < 0: divSmall(acc, Pow10[-scale], false)
  elif op == ':':
    if val == 0'u64: return false
    if isZero(acc):
      zeroDec(acc)
      return true
    if scale < 0: mulSmall(acc, Pow10[-scale])
    divSmall(acc, val, true)
  else:
    acc = smallDec(val, scale, false)
  checkBounds(acc)
```

The main loop reads keys line by line so repeated `[=]` tokens on one line stay inside the same test case.

```nim
      if k >= '0' and k <= '9':
        if not entering:
          entering = true; hasDot = false
          digits = 0; scale = 0; curVal = 0'u64
        if digits < 8 and not (k == '0' and digits == 0 and not hasDot):
          curVal = curVal * 10'u64 + uint64(ord(k) - ord('0'))
          if hasDot: dec scale
          inc digits
      elif k == '.':
        if not entering:
          entering = true; hasDot = true
          digits = 0; scale = 0; curVal = 0'u64
        else:
          hasDot = true
      elif k == '+' or k == '-' or k == 'x' or k == ':' or k == '=':
        if entering:
          if not applyOp(acc, op, curVal, scale): hasErr = true
          entering = false; hasDot = false
          digits = 0; scale = 0; curVal = 0'u64
        op = if k == '=': '\0' else: k
```

## Complexity

Let `t` be the number of test cases, `k` the keystrokes per line, and `L = 29` the fixed limb count.
Time complexity is `O(t * k * L)` because each operation scans the 29 limbs once.
Space complexity is `O(B)` for the fixed `2^18`-byte input and output buffers plus `O(L)` calculator state.
