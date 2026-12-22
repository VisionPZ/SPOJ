# BRACKETS - Fully Parenthesized Expression (SPOJ)

https://www.spoj.com/problems/BRACKETS/

## Problem

You are given `n` valid arithmetic expressions, one per line.
Rewrite each expression so it is fully parenthesized with no extra parentheses.

The operators `*`, `/`, and `%` have high precedence.
The operators `+` and `-` have low precedence.
All five operators are binary and left-associative.

Input contains only digits `0-9`, operators `+-*/%`, and parentheses `()`.
The expression does not need to evaluate cleanly, such as division by zero.

| Item | Value |
| --- | --- |
| Test cases `n` | `1 <= n <= 1000` |
| Expression length | `1 <= len(s) <= 255` |
| Operators | High: `* / %`, Low: `+ -` |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Sample input:

```
6
42
1+2*3
1%6*2
2/0
(1+((61%(3+6))*7))
(((((1)))))
```

Sample output:

```
(42)
(1+(2*3))
((1%6)*2)
(2/0)
(1+((61%(3+6))*7))
(1)
```

## Idea

Parse each expression into a flat array-based abstract syntax tree (AST).
Use an iterative shunting-yard parser with two precedence levels.

Emit the AST without recursion using an explicit task stack.
Wrap every binary operator node in one pair of parentheses.
Wrap a leaf number only when it is the root of the entire expression.

## Why It Works

1. The shunting-yard loop pops operators while the stack top has precedence `>=` the current operator.
   That enforces both `* / %` over `+ -` and left-associativity within each level.
2. Parentheses in the input guide grouping during parsing and are discarded afterward.
   Redundant wrappers like `(((((1)))))` collapse to one leaf node.
3. Digits are stored as `(start, end)` slices into the input buffer.
   Multi-digit values, leading zeros, and `/0` pass through unchanged without integer overflow.
4. A single-node root leaf prints as `(digits)` to match samples `42` and `(((((1)))))`.
   Inside binary operations, leaves print without extra parentheses.
5. Each binary node pushes `)`, right child, operator, left child, and `(` onto `taskStack`.
   Popping in reverse order outputs `(left op right)` in linear time.

| Variable | Meaning |
| --- | --- |
| `nodeOp` | Operator character, or `'\0'` for a number leaf |
| `nodeLeft`, `nodeRight` | Child node IDs, or `[start, end)` slice bounds for a leaf |
| `opStack`, `valStack` | Shunting-yard operator and AST node stacks |
| `taskStack` | Iterative emitter stack; negative entries store `-ord(ch)` |
| `FlushBlockBytes` | Output buffer flush threshold (`1 shl 18` bytes) |

In sample `1+2*3`, the parser builds `('+', 1, ('*', 2, 3))`.
The emitter prints `(1+(2*3))`.
In sample `1%6*2`, equal precedence pops `%` before pushing `*`, giving `((1%6)*2)`.

## Code

Operator precedence and AST reduction:

```nim
proc precedenceOf(op: char): int =
  case op
  of '+', '-':
    return 1
  of '*', '/', '%':
    return 2
  else:
    return 0

proc appendSlice(sliceStart: int, sliceEnd: int) =
  for idx in sliceStart ..< sliceEnd:
    outputBuffer.add(inputData[idx])

proc reduceTopOperator(nodeCount: var int, opTop: var int, valTop: var int) =
  dec opTop
  let op = opStack[opTop]
  dec valTop
  let rightNode = valStack[valTop]
  dec valTop
  let leftNode = valStack[valTop]
  let newNode = nodeCount
  inc nodeCount
  nodeOp[newNode] = op
  nodeLeft[newNode] = leftNode
  nodeRight[newNode] = rightNode
  valStack[valTop] = newNode
  inc valTop
```

Iterative shunting-yard parsing and stack-based emission:

```nim
proc parenthesizeExpr(exprStart: int, exprEnd: int) =
  var nodeCount = 0
  var opTop = 0
  var valTop = 0
  var pos = exprStart
  while pos < exprEnd:
    let ch = inputData[pos]
    if ch >= '0' and ch <= '9':
      let numStart = pos
      while pos < exprEnd and inputData[pos] >= '0' and inputData[pos] <= '9':
        inc pos
      let leafNode = nodeCount
      inc nodeCount
      nodeOp[leafNode] = '\0'
      nodeLeft[leafNode] = numStart
      nodeRight[leafNode] = pos
      valStack[valTop] = leafNode
      inc valTop
    elif ch == '(':
      opStack[opTop] = '('
      inc opTop
      inc pos
    elif ch == ')':
      while opTop > 0 and opStack[opTop - 1] != '(':
        reduceTopOperator(nodeCount, opTop, valTop)
      if opTop > 0:
        dec opTop
      inc pos
    else:
      let curPrec = precedenceOf(ch)
      while opTop > 0 and precedenceOf(opStack[opTop - 1]) >= curPrec:
        reduceTopOperator(nodeCount, opTop, valTop)
      opStack[opTop] = ch
      inc opTop
      inc pos
  while opTop > 0:
    reduceTopOperator(nodeCount, opTop, valTop)
  if valTop <= 0:
    outputBuffer.add('\n')
    return
  let rootNode = valStack[valTop - 1]
  if nodeOp[rootNode] == '\0':
    outputBuffer.add('(')
    appendSlice(nodeLeft[rootNode], nodeRight[rootNode])
    outputBuffer.add(')')
  else:
    var taskTop = 0
    taskStack[taskTop] = rootNode
    inc taskTop
    while taskTop > 0:
      dec taskTop
      let task = taskStack[taskTop]
      if task < 0:
        outputBuffer.add(char(-task))
      elif nodeOp[task] == '\0':
        appendSlice(nodeLeft[task], nodeRight[task])
      else:
        taskStack[taskTop] = -ord(')')
        inc taskTop
        taskStack[taskTop] = nodeRight[task]
        inc taskTop
        taskStack[taskTop] = -ord(nodeOp[task])
        inc taskTop
        taskStack[taskTop] = nodeLeft[task]
        inc taskTop
        taskStack[taskTop] = -ord('(')
        inc taskTop
  outputBuffer.add('\n')
```

## Complexity

Let `n` be the number of expressions and `L` be the maximum expression length (`L <= 255`).

- Parsing time per expression: `O(L)`, since each character and operator enters and leaves each stack once.
- Emission time per expression: `O(L)`, since the output has at most `2 * L - 1` characters (up to 509 bytes).
- Total time: `O(n * L)`.
- Extra space: `O(L)` fixed arrays for the AST and stacks, plus input and `FlushBlockBytes` output buffers.
