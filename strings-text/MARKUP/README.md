# MARKUP — Mark-up (SPOJ)

<https://www.spoj.com/problems/MARKUP/>

## Problem

Strip formatting commands from a marked-up text and output only the plain
text. Each command starts with a backslash and is followed by a letter.
Recognized commands are `\b` (toggle bold), `\i` (toggle italic), `\s`
(set font size, optionally followed by a number with a decimal point), and
`\*` (toggle processing on and off). An unrecognized command prints its
letter as text (for example `\\` prints a single `\`). When processing is
off, every character is literal except `\*` which turns processing back on.

| Item | Value |
|---|---|
| Input | plain text with `\` commands, terminated by EOF |
| Output | the same text with all commands stripped |
| Time limit | 1 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |
| Languages | All |

### Sample

**Input**
```
\s18.\bMARKUP sample\b\s
\*For bold statements use the \b command.\*
If you wish to \iemphasize\i something use the \\i command.
For titles use \s14BIG\s font sizes, 14 points usually works well.
Remember that all of the commands toggle except for the \\s command.
```

**Output**
```
MARKUP sample
For bold statements use the \b command.
If you wish to emphasize something use the \i command.
For titles use BIG font sizes, 14 points usually works well.
Remember that all of the commands toggle except for the \s command.
```

## Idea

The problem asks for a one-pass state machine, like a scanner that reads
a telegram ribbon and snips out the control codes. The state is a single
flag (processing on or off) plus the position in the input. Every byte is
either a normal character (copied to output) or part of a command that is
skipped. The naive approach of splitting the input into lines and looking
for patterns with `find` would scan parts of the input more than once.
A byte-by-byte walk through the whole buffer costs exactly one look per
character and never backtracks.

## Why It Works

1.  **Commands start with `\`.** When processing is on, every `\` begins
    a command. The byte after the `\` decides the length of the skip.

2.  **Toggle commands skip exactly two bytes.** `\b` and `\i` toggle a
    style flag and are removed. `\*` flips the processing flag and is
    removed.

3.  **`\s` absorbs an optional number.** After `\s` the parser reads
    digits and at most one decimal point. All of those bytes are skipped.

4.  **Default case prints the letter.** `\x` with an unrecognized letter
    produces `x` in the output. The backslash is consumed, the letter is
    written.

5.  **Processing off makes all bytes literal.** Every byte (including `\`)
    goes directly to output, except that `\*` still turns processing back
    on.

### Worked example

Input:
```
\bHello \*world\* again\b
```

| Position | Byte | Processing | Action | Output |
|---|---|---|---|---|
| 0 | `\` | on | start command | |
| 1 | `b` | on | toggle bold skip `\b` | |
| 2 | `H` | on | normal | `H` |
| 3 | `e` | on | normal | `e` |
| 4 | `l` | on | normal | `l` |
| 5 | `l` | on | normal | `l` |
| 6 | `o` | on | normal | `o` |
| 7 | ` ` | on | normal | ` ` |
| 8 | `\` | on | start command | |
| 9 | `*` | on | toggle processing off | |
| 10 | `w` | off | literal | `w` |
| 11 | `o` | off | literal | `o` |
| 12 | `r` | off | literal | `r` |
| 13 | `l` | off | literal | `l` |
| 14 | `d` | off | literal | `d` |
| 15 | `\` | off | check if `\*` | |
| 16 | `*` | off | toggle processing on | |
| 17 | ` ` | on | normal | ` ` |
| 18 | `a` | on | normal | `a` |
| 19 | `g` | on | normal | `g` |
| 20 | `a` | on | normal | `a` |
| 21 | `i` | on | normal | `i` |
| 22 | `n` | on | normal | `n` |
| 23 | `\` | on | start command | |
| 24 | `b` | on | toggle bold skip `\b` | |

Output: `Hello world again`

## Code

```cpp
    char next = inputBuffer[pos + 1];
    switch (next) {
      case 'b':
        boldOn = !boldOn;
        pos += 2;
        break;
      case 'i':
        italicOn = !italicOn;
        pos += 2;
        break;
```
Toggle bold or italic. The flag is tracked but never printed — the
problem only asks to strip the commands. Two bytes skipped.

```cpp
      case 's': {
        int start = pos + 2;
        int end = start;
        bool hasDigit = false;
        bool hasDot = false;
        while (end < (int)inputLen) {
          char d = inputBuffer[end];
          if (d >= '0' && d <= '9') {
            hasDigit = true;
            end++;
          } else if (d == '.' && !hasDot) {
            hasDot = true;
            end++;
          } else {
            break;
          }
        }
        if (hasDigit || hasDot) {
          pos = end;
        } else {
          pos += 2;
        }
        break;
      }
```
The `\s` command swallows an optional number (digits plus at most one
dot). Valid forms: `12`, `9.5`, `11.`, `.5`. If nothing numeric follows,
the two bytes `\s` are skipped.

```cpp
      case '*':
        processing = false;
        pos += 2;
        break;
      default:
        writeChar(next);
        pos += 2;
        break;
```
`\*` turns processing off for later characters. Any other letter after
`\` is printed as plain text (`\x` → `x`).

```cpp
    if (!processing) {
      if (c == '\\') {
        if (pos + 1 < (int)inputLen && inputBuffer[pos + 1] == '*') {
          processing = true;
          pos += 2;
          continue;
        }
      }
      writeChar(c);
      pos++;
      continue;
    }
```
When processing is off, every byte is literal except `\*` which flips
back on. A standalone `\` character is written out.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | O(N) | O(N) |
| Parse and write | O(N) | O(buffer) |
| Total | O(N) | O(N) |

One pass over the input, one pass over the output, no backtracking. A
per-line or per-pattern approach would scan the same bytes multiple
times for the number-scanning phase.