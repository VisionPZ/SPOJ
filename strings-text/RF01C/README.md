# RF01C — CALENTAMIENTO GRADO 10 Y 11 (SPOJ)

<https://www.spoj.com/problems/RF01C/>

## Problem

A shopping center assigns an integer code to every store in an ordered list of store names. Each letter adds its zero-based alphabet rank, its zero-based letter index, and the store's zero-based array index, omitting `ñ`.

Each input line holds one braced array of double-quoted store names such as `{"CBA", "DDD"}`. Print `{c0,c1,...}` per array on its own line with no spaces after commas. Alphabet ranks run from `A` = 0 through `Z` = 25 regardless of letter case.

The bounds and judge limits from the statement:

| Item | Bound |
|---|---|
| Input arrays | one braced array per line until `EOF` |
| Alphabet | 26 ASCII letters (`ñ` omitted) |
| Judge limits | 1000 ms, 1536 MB |

Linear byte scanning keeps runtime proportional to input size.

The sample cases with outputs from the statement:

```
{"CBA", "DDD"}
{"Exito", "Carulla", "Andes"}
{"Sutimax", "Remonx", "Gaming"}
{"AAA"}
```

```
{6,15}
{78,89,58}
{121,104,72}
{3}
```

## Idea

Scoring a store name works like pricing letter tiles where each tile pays its face value plus its slot number and store number. A single-pass byte scanner walks the quoted names in place and computes each letter's contribution in `O(1)` time by ASCII subtraction. Splitting lines on commas and searching an alphabet string per character allocates substrings and scans up to 26 letters every time. Direct byte arithmetic computes every store code in one pass with zero intermediate strings.

## Why It Works

Four facts justify the scanner.

1. Both `'A'` through `'Z'` and `'a'` through `'z'` occupy contiguous ASCII codes, so subtracting `upperLetterBase` or `lowerLetterBase` gives `0..25`.
2. Omitting `ñ` removes the 15th Spanish letter, leaving the exact 26-letter ASCII alphabet where `'o'` has rank 14.
3. In UTF-8, `ñ` and `Ñ` encode as two bytes above 127, so accepting only ASCII letters skips them without advancing `letterIndex`.
4. Summing `rank + letterIndex + storeIndex` across `L` accepted letters equals `alphabetSum + L * (L - 1) / 2 + storeIndex * L`.

The main variables in the calculation:

| Term | Meaning |
|---|---|
| `upperLetterBase` | ASCII code 65 for `'A'` |
| `lowerLetterBase` | ASCII code 97 for `'a'` |
| `storeIndex` | zero-based position of the current store inside `{...}` |
| `letterIndex` | zero-based position among accepted ASCII letters of the store name |
| `storeCode` | accumulated sum of ranks and indices for one store |

Each accepted byte updates `storeCode` and `letterIndex` in constant time.

A script-generated trace on the second sample line `{"Exito", "Carulla", "Andes"}`:

```
store 0 "Exito": E(4+0+0=4) + x(23+1+0=24) + i(8+2+0=10) + t(19+3+0=22) + o(14+4+0=18) -> 78
store 1 "Carulla": C(2+0+1=3) + a(0+1+1=2) + r(17+2+1=20) + u(20+3+1=24) + l(11+4+1=16) + l(11+5+1=17) + a(0+6+1=7) -> 89
store 2 "Andes": A(0+0+2=2) + n(13+1+2=16) + d(3+2+2=7) + e(4+3+2=9) + s(18+4+2=24) -> 58
```

Joining the three totals inside braces produces `{78,89,58}`.

## Code

**Constants and bulk input.** All standard input is read once into `inputData` before scanning begins.

```nim
const upperLetterBase = 65
const lowerLetterBase = 97
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
```

Appending into one string avoids repeated stream formatting overhead during parsing. The read loop touches each input byte once.

**Store name scanner.** Each quoted name is scored in place until the closing quote.

```nim
proc scanStoreCode(data: string, scanPos: var int, storeIndex: int): int64 =
  var letterIndex = 0
  var storeCode: int64 = 0
  while scanPos < data.len and data[scanPos] != '"':
    let currentChar = data[scanPos]
    if currentChar >= 'A' and currentChar <= 'Z':
      storeCode += int64(int(currentChar) - upperLetterBase + letterIndex + storeIndex)
      inc letterIndex
    elif currentChar >= 'a' and currentChar <= 'z':
      storeCode += int64(int(currentChar) - lowerLetterBase + letterIndex + storeIndex)
      inc letterIndex
    inc scanPos
  if scanPos < data.len and data[scanPos] == '"':
    inc scanPos
  return storeCode
```

The loop runs over the bytes between quotes and skips non-ASCII bytes such as UTF-8 `ñ` without incrementing `letterIndex`. Using `int64` prevents overflow on long store lists, and each byte costs `O(1)` time.

**Braced array driver and block output.** The outer loop locates each `{...}` group and flushes `outputBuffer` in 256 KiB blocks.

```nim
var scanPos = 0
var outputBuffer = ""

while scanPos < inputData.len:
  while scanPos < inputData.len and inputData[scanPos] != '{':
    inc scanPos
  if scanPos >= inputData.len:
    break
  inc scanPos
  outputBuffer.add '{'
  var storeIndex = 0
  while scanPos < inputData.len:
    while scanPos < inputData.len and inputData[scanPos] != '"' and inputData[scanPos] != '}':
      inc scanPos
    if scanPos >= inputData.len:
      break
    if inputData[scanPos] == '}':
      inc scanPos
      break
    inc scanPos
    let storeCode = scanStoreCode(inputData, scanPos, storeIndex)
    if storeIndex > 0:
      outputBuffer.add ','
    outputBuffer.add $storeCode
    inc storeIndex
  outputBuffer.add "}\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
```

Scanning directly to `'"'` or `'}'` handles empty arrays `{}` and optional spaces after commas without branching on whitespace. Flushing every `flushBlockBytes` bytes bounds output buffer growth and keeps write calls rare.

## Complexity

The table below breaks down time and space for `B` input bytes.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(B)` | `O(B)` |
| Byte scan and scoring | `O(B)` | `O(1)` |
| Block output | `O(B)` | `O(flushBlockBytes)` |

Every phase visits the input or output bytes a constant number of times.

The asymptotic totals for an input of `B` bytes:

| Measure | Big O |
|---|---|
| Time | `O(B)` |
| Space | `O(B)` |

Splitting strings and searching a 26-letter alphabet table per character multiplies constant factors and heap traffic, whereas byte scanning finishes in one linear pass.
