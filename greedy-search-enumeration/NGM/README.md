# NGM — A Game with Numbers (SPOJ)

<https://www.spoj.com/problems/NGM/>

## Problem

Two players write a two-digit number, one digit each, and take turns replacing a digit. The player who writes a zero in the units place wins. Given the starting number, report the winner and the number of moves.

Input is a single integer. Output is the winner (`1` or `2`) and the final move count on separate lines.

| Constraint | Value |
|---|---|
| Starting value | 10..99 |
| Time limit | 1 s |
| Memory limit | 1536 MB |

Sample:

```text
11
```

```text
1
1
```

## Idea

The units digit decides the game. If it is already zero, player 2 wins immediately. Otherwise player 1 writes zero on the first move and wins. The whole answer is a last-digit test.

## Why It Works

1. A move changes one digit, so the units digit is the target.
2. A units digit of zero ends the game at once.
3. Any nonzero units digit lets player 1 set it to zero.

| Term | Meaning |
|---|---|
| `lastDigit` | `startValue mod 10` |
| winner | 2 when `lastDigit` is 0, else 1 |
| moves | 1 in both cases |

Worked example: start 11 has `lastDigit = 1`, so player 1 writes 0 and wins in 1 move.

## Code

Reading and buffering the input:

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
```

The decision and output:

```nim
  let lastDigit = int(startValue mod 10)
  if lastDigit == 0:
    appendOutput("2\n")
  else:
    appendOutput("1\n")
```

The scanner that finds the next number:

```nim
proc nextInt64(data: string, pos: var int): int64 =
  var value: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - firstDigitValue)
    pos += 1
  return value
```

## Complexity

Time is O(1) per number and O(n) for the input. Space is O(n) for the input buffer. A naive simulation of both players is unnecessary.
