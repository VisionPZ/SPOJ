# CARL — Carl (SPOJ)

https://www.spoj.com/problems/CARL/

## Problem

Each input line holds one random expression in Carl syntax. An expression is either an integer or a triple `(p e1 e2)` that adds `e2` to `e1` with probability `p` and subtracts `e2` otherwise.

Read lines until `()` appears, and print the expected value of each expression to two decimal places.

The table lists the contract and judge limits.

| Item | Value |
|---|---|
| Input | One expression per line, ending with `()` |
| Output | Expected value per line, two decimal places |
| Time limit | 0.200 s |
| Memory limit | 1536 MB |
| Source limit | 512 B |

The score is the length of the source program in bytes.

Sample input:

```text
7
(.5 3 9)
()
```

Sample output:

```text
7.00
3.00
```

## Idea

Think of a balancing tray where each opening bracket puts one weight on the scale and each closing bracket folds the last two values together. We walk each line left to right with two stacks: one for weights `2p - 1`, and one for partial values.

Every character is scanned once in `O(1)` amortized time per token. Evaluating every random branch instead would take `O(2^k)` time for `k` nested brackets.

Two flat stacks give linear time, zero recursion depth, and compact source code.

## Why It Works

1. An integer `n` has expected value `E[n] = n`.
2. For `(p e1 e2)`, let `x = E[e1]` and `y = E[e2]`. Its value is `x + y` with chance `p`, else `x - y`.
3. Linearity of expectation combines both outcomes into `p(x + y) + (1 - p)(x - y) = x + (2p - 1)y`.
4. Each `(` pushes `w = 2p - 1` onto stack `p`. Each number pushes onto stack `v`. Each `)` pops `y`, `x`, and `w`, pushing `x + w * y`.
5. Checking `r == "-0.00"` turns negative zero from rounding or cancellation into `"0.00"`.

The table defines every term used in the formula.

| Term | Meaning |
|---|---|
| `p` | Probability between `0` and `1` (inclusive) |
| `w` | Signed weight `2p - 1` for the right operand |
| `x` | Expected value of the left subexpression `e1` |
| `y` | Expected value of the right subexpression `e2` |

Each closing bracket collapses one `(p e1 e2)` triple using that weight.

The table traces `(.5 (.25 8 4) (0.75 -2 6))` token by token.

| Token | Action | Stack `p` | Stack `v` |
|---|---|---|---|
| `(.5` | Push `w = 2(0.5) - 1 = 0` | `[0]` | `[]` |
| `(.25` | Push `w = 2(0.25) - 1 = -0.5` | `[0, -0.5]` | `[]` |
| `8` | Push `8` | `[0, -0.5]` | `[8]` |
| `4` | Push `4` | `[0, -0.5]` | `[8, 4]` |
| `)` | Compute `8 + (-0.5) * 4 = 6` | `[0]` | `[6]` |
| `(0.75` | Push `w = 2(0.75) - 1 = 0.5` | `[0, 0.5]` | `[6]` |
| `-2` | Push `-2` | `[0, 0.5]` | `[6, -2]` |
| `6` | Push `6` | `[0, 0.5]` | `[6, -2, 6]` |
| `)` | Compute `-2 + 0.5 * 6 = 1` | `[0]` | `[6, 1]` |
| `)` | Compute `6 + 0 * 1 = 6` | `[]` | `[6]` |

The final value on stack `v` prints as `6.00`.

Note on formatting: if a value is `-0.0` or `-2.22e-16` after cancellation, decimal formatting emits `"-0.00"`. Replacing `"-0.00"` with `"0.00"` avoids negative zero while leaving negative non-zero values unchanged.

## Code

Imports and state — two reusable stacks (`p` for weights, `v` for values) and one output buffer `o`:

```nim
{.passC:"-O3".}
import parseutils,strutils
var
 s,o,r:string
 p,v:seq[float]
 x:float
 i:int
```

Loop runs with zero per-line stack allocation; `p` and `v` drain back to empty on every line. `parseFloat` reads signed integers, decimals, leading dots like `.5`, and exponents directly without slicing substrings. Cost is `O(1)` setup.

Scanner and stack evaluator — handles arbitrary whitespace, tight brackets, and the `()` sentinel:

```nim
while stdin.readLine s:
 i=0
 while i<s.len:
  if s[i]<=' ':i.inc
  elif s[i]=='(':
   i.inc
   while s[i]<=' ':i.inc
   if s[i]==')':stdout.write o;quit 0
   i+=parseFloat(s,x,i);p.add 2*x-1
  elif s[i]==')':i.inc;x=v.pop;v[^1]+=p.pop*x
  else:i+=parseFloat(s,x,i);v.add x
```

When `(` is followed by `)`, the program flushes `o` and exits immediately before reading any trailing lines. Popping `v` into `x` before reading `v[^1]` guarantees the right operand is removed first. Each byte is visited at most once, so the loop costs `O(L)` for line length `L`.

Output formatting and flush — guards blank lines and normalizes negative zero:

```nim
 if v.len>0:r=formatFloat(v.pop,ffDecimal,2);o.add (if r=="-0.00":"0.00"else:r)&'\n'
stdout.write o
```

Checking `v.len > 0` skips empty or whitespace-only lines cleanly. One `stdout.write o` writes the entire output buffer in a single call. Cost is `O(1)` per output line.

## Complexity

Let `N` be total input bytes, `D` be maximum bracket nesting depth, and `M` be total output bytes.

The table breaks down time and space by phase.

| Phase | Time | Space |
|---|---|---|
| Read and scan input | `O(N)` | `O(D)` stacks plus longest line |
| Evaluate stack ops | `O(N)` | `O(D)` |
| Format and buffer output | `O(M)` | `O(M)` |
| Total | `O(N + M)` | `O(N + M)` |

Expanding every random choice in a tree of `k` brackets would cost `O(2^k)` time instead of `O(N)`.

Linear parsing and flat stacks keep runtime and source size minimal.
