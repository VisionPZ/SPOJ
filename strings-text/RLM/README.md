# RLM - Run-Length Mathematics (SPOJ)

<https://www.spoj.com/problems/RLM/>

## Problem

Each line is an arithmetic expression whose two operands are written in run-length form, and the answer must be printed in the same form. A run of equal digits becomes its length followed by the digit, so 44455 is written 3425, and a run longer than nine is split greedily, so fifteen 1s become 9161.

Input: one expression per line, as `operand operator operand`, with the operator one of `+`, `-`, `*`, `/`, read until the end of file. Output: the same expression, then ` = `, then the encoded result.

| item | bound |
|---|---|
| operands and results | fit in signed 64-bit integers |
| runs | split into chunks of at most nine digits |
| division | integer division, never by zero |
| time limit | 1 s |
| source limit | 4096 B |

Sample input:

```
11 + 11
988726 - 978625
12 * 41
1124 / 1112
13 * 33
15 / 16
```

Sample output:

```
11 + 11 = 12
988726 - 978625 = 919111
12 * 41 = 42
1124 / 1112 = 1112
13 * 33 = 39
15 / 16 = 10
```

## Idea

Unpack each operand, compute with ordinary integers, then pack the answer back. Think of unzipping a packed suitcase, using what is inside, and zipping it up again. Decoding reads count-digit pairs, and encoding groups the result's equal digits into chunks of at most nine, so a line costs time linear in its length. Doing the arithmetic directly on packed digits would need a carry scheme across variable-length runs; unpacking first keeps the code exact and short.

## Why It Works

1. Decoding expands each count-digit pair in order, so the value equals the number the pairs describe.
2. The four operators act on ordinary 64-bit integers, and the statement guarantees every operand and result fits and none is negative.
3. Encoding groups adjacent equal digits and chops each group into chunks of at most nine, which is the greedy rule the statement defines.
4. Decoding an encoded value returns its digits, so the printed answer is a valid encoding of the computed result.

| term | meaning |
|---|---|
| `decodeRunLength` | expands count-digit pairs into a 64-bit value |
| `encodeRunLength` | groups decimal digits and splits runs into chunks of at most nine |

Worked example, generated with the oracle: take `988726 - 978625`. The left operand expands to 8888888887777777766 and the right one to 7777777776666666655. Their difference is 1111111111111111111, nineteen 1s. Encoding takes nine 1s as `91`, nine more as `91`, and the last one as `11`, so the line prints `919111`.

## Code

Decoding one operand: each pair repeats a digit, and the loop stops on a dangling half pair.

```cpp
  for (std::size_t index = 0; index + 1 < encoded.size(); index += 2) {
    int repeat = encoded[index] - '0';
    int digit = encoded[index + 1] - '0';
    for (int step = 0; step < repeat; step++) {
      value = value * 10 + digit;
    }
  }
```

Encoding a result: one pass over the decimal digits, and each run is cut into chunks of at most nine.

```cpp
    int run = end - start;
    while (run > 0) {
      int chunk = run > 9 ? 9 : run;
      encoded += static_cast<char>('0' + chunk);
      encoded += digits[start];
      run -= chunk;
    }
```

Reading a line: the scan takes digits, one operator character, and digits, and a blank line is skipped.

```cpp
    if (std::sscanf(line.c_str(), " %255[0-9] %c %255[0-9]", first, &operation,
                    second) != 3) {
      continue;
    }
```

Dispatching the operator on the decoded values.

```cpp
    if (operation == '+') {
      result = left + right;
    } else if (operation == '-') {
      result = left - right;
    } else if (operation == '*') {
      result = left * right;
    } else {
      result = left / right;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| decode one operand | O(encoded length) | O(1) |
| arithmetic | O(1) | O(1) |
| encode one result | O(decimal digits) | O(decimal digits) |
| whole input | O(total input bytes) | O(longest line) |

| measure | Big O |
|---|---|
| time | O(total input bytes) |
| space | O(longest line) |

Each input byte is read once and each result digit is written once, so the run is linear in the input size. Column arithmetic on the packed digits would be no faster and much harder to keep exact.
