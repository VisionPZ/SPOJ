# IPCELLS — Cells (SPOJ)

<https://www.spoj.com/problems/IPCELLS/>

## Problem

A spreadsheet holds cells, and each cell's formula may mention other cells. Compute the value of every cell and print the cells in alphabetical order.

Input starts with the number of test cases. Each case is preceded by a blank line and starts with the number of cells. Each of the next lines has the form "CELL = EXPRESSION". An expression mixes integers, cell names and the operators +, -, *, / with the usual precedence. Division rounds down, the dividend is never negative and the divisor is positive. Every referenced cell is defined and there are no cycles.

For each test case, print one line per cell as "CELL = VALUE", sorted by cell name in ASCII order. A blank line between cases is allowed but not required.

| Item | Bound |
|---|---|
| Test cases | T ≤ 200 |
| Cells in one case | N ≤ 500 |
| Cell value | fits a 32-bit signed integer |
| Judge limit | 1.002 s, 1536 MB |
| Source cap | 50000 bytes |

The case and cell bounds drive the design: at most 100000 formulas in total, so one linear pass over all tokens is enough.

The sample, reconstructed from the statement (its line breaks are lost on the page):

```
2

3
A47 = 5 + ZZ22
ZZ22 = 3
A9 = 13 + A47 * ZZ22

2
A1 = 4 / 7 + 4 / 7
B2 = 3 * 3 / 7
```

The sample output:

```
A47 = 8
A9 = 37
ZZ22 = 3
A1 = 0
B2 = 1
```

## Idea

The aha moment: a spreadsheet is a ball of yarn. Each cell pulls on the cells it names, so follow every thread to the cells that pull on nothing, then wind back outward.

The program stores each formula as a token list in a hash table. A recursive-descent parser reads it in three layers: a factor is one number or one cell, a term chains factors with * and /, and an expression chains terms with + and -. A second table caches values, so a cell named ten times is computed once.

The cost is one table lookup per token. The naive way re-evaluates a shared cell at every mention, and a chain of cells can then blow up exponentially. Caching caps each cell at one evaluation.

## Why It Works

1. The statement promises no cycles, so following references always reaches a cell with no dependencies and the recursion terminates.
2. Caching is safe because a cell has one fixed value per test case, and both tables are rebuilt for each case.
3. The parser splits work by precedence: a term handles * and / left to right, then an expression handles + and - left to right.
4. The dividend is non-negative and the divisor positive, so `div` matches rounding down.
5. Every intermediate value fits a 32-bit signed integer, so the wider `int` of the machine never overflows.

| Term | Meaning |
|---|---|
| `ExpressionTable` | maps a cell name to its formula tokens |
| `ValueTable` | caches the value of each computed cell |
| `parseFactor` | reads one number or one cell |
| `parseTerm` | chains factors with * and / |
| `parseExpression` | chains terms with + and - |

The two tables and the three parser layers cover every formula.

A script trace for one small case:

```
A1 = 6 + 2 * 3
   2 * 3 = 6
   6 + 6 = 12
A1 = 12
B1 = A1 / 4 - 1
   12 / 4 = 3
   3 - 1 = 2
B1 = 2
```

The trace shows the sample rule: multiplication and division finish before addition and subtraction.

## Code

**Bulk input.** The whole stream is read once into one string.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add newlineChar
```

Every line is appended with a newline, so later code walks the buffer by index. One pass over the input replaces a syscall per line.

**Token splitter.** A formula line becomes a list of whitespace-separated tokens.

```nim
proc splitTokens(line: string): seq[string] =
  result = @[]
  var position = 0
  while position < line.len:
    while position < line.len and (line[position] == spaceChar or line[position] == tabChar):
      inc position
    if position >= line.len:
      break
    let start = position
    while position < line.len and line[position] != spaceChar and line[position] != tabChar:
      inc position
    result.add line[start ..< position]
```

Spaces and tabs both separate tokens, and repeated separators are skipped. Each character is visited once.

**Memoized cell lookup.** A cell is computed on first use and cached.

```nim
proc evaluateCell(cell: string, expressions: ExpressionTable,
                  values: var ValueTable): int =
  if values.hasKey(cell):
    return values[cell]
  let tokens = expressions[cell]
  var position = 0
  let value = parseExpression(tokens, position, expressions, values)
  values[cell] = value
  return value
```

The cache check returns at once on a repeat reference. The first visit parses the formula and stores the result, so a shared cell costs its tokens once.

**Recursive descent.** Precedence comes from the grammar, not from a table.

```nim
proc parseExpression(tokens: seq[string], position: var int,
                     expressions: ExpressionTable,
                     values: var ValueTable): int =
  result = parseTerm(tokens, position, expressions, values)
  while position < tokens.len and (tokens[position] == "+" or tokens[position] == "-"):
    let operator = tokens[position]
    inc position
    let rightValue = parseTerm(tokens, position, expressions, values)
    if operator == "+":
      result = result + rightValue
    else:
      result = result - rightValue
```

The loop consumes + and - left to right after each term has resolved its own * and /. Each token is read once.

**Main loop.** Formulas are stored, then names are sorted before output.

```nim
  for definitionIndex in 0 ..< cellCount:
    let formula = nextNonBlank(inputData, readPos)
    let parts = splitTokens(formula)
    let cellName = parts[0]
    expressions[cellName] = parts[2 .. ^1]
    cellNames.add cellName
```

The token before the equals sign is the cell name, and the rest is its expression. Sorting the names gives the required ASCII order.

**Block output.** Text accumulates and flushes in large blocks.

```nim
proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

One write drains each block, so memory stays at the block size and the stream layer is not called per line.

## Complexity

Costs per test case, with L tokens, N cells and B output bytes.

| Phase | Time | Space |
|---|---|---|
| Read input | O(input bytes) | O(input bytes) |
| Split formulas | O(L) | O(L) |
| Evaluate cells | O(L) | O(N) |
| Sort names | O(N log N) | O(N) |
| Write output | O(B) | O(flush block) |

Every phase is linear except the sort, which touches only N names.

| Measure | Big O |
|---|---|
| Time | O(L + N log N) per case |
| Space | O(input + N) |

Re-evaluating shared cells can be exponential in a dependency chain. The cache caps each cell at one evaluation, so the chain stays linear.
