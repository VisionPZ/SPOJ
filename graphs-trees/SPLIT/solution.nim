{.push checks: off.}
{.passC: "-O3".}

import strutils, sequtils

const flushBlockBytes = 1 shl 18

type
  Node = ref NodeObj
  NodeObj = object
    kind: char
    left, right: Node
    minW, minH, actW, actH: int

proc parse(s: cstring; pos: var int): Node =
  let ch = s[pos]
  inc pos
  result = Node(kind: ch)
  if ch notin {'A'..'Z'}:
    result.left = parse(s, pos)
    result.right = parse(s, pos)

proc computeMin(node: Node) =
  if node.kind in {'A'..'Z'}:
    node.minW = 2
    node.minH = 2
    return
  computeMin(node.left)
  computeMin(node.right)
  if node.kind == '|':
    node.minW = node.left.minW + node.right.minW
    node.minH = max(node.left.minH, node.right.minH)
  else:
    node.minW = max(node.left.minW, node.right.minW)
    node.minH = node.left.minH + node.right.minH

proc computeActual(node: Node; w, h: int) =
  node.actW = w
  node.actH = h
  if node.kind in {'A'..'Z'}:
    return
  if node.kind == '|':
    let sumW = node.left.minW + node.right.minW
    let leftW = (node.left.minW * w + sumW - 1) div sumW
    let rightW = w - leftW
    computeActual(node.left, leftW, h)
    computeActual(node.right, rightW, h)
  else:
    let sumH = node.left.minH + node.right.minH
    let topH = (node.left.minH * h + sumH - 1) div sumH
    let botH = h - topH
    computeActual(node.left, w, topH)
    computeActual(node.right, w, botH)

proc renderLeaf(g: var seq[string]; node: Node; top, left: int) =
  let bot = top + node.minH - 1
  let rit = left + node.minW - 1
  g[top][left] = node.kind
  for c in left+1 .. rit-1:
    g[top][c] = '-'
    g[bot][c] = '-'
  for r in top+1 .. bot-1:
    g[r][left] = '|'
    g[r][rit] = '|'
  if top < bot:
    g[bot][left] = '|'

proc drawBoundaries(g: var seq[string]; node: Node; top, left: int) =
  if node.kind in {'A'..'Z'}:
    renderLeaf(g, node, top, left)
    return
  let bot = top + node.actH - 1
  let rit = left + node.actW - 1
  if node.kind == '|':
    let bc = left + node.left.actW
    drawBoundaries(g, node.left, top, left)
    drawBoundaries(g, node.right, top, bc)
    for r in top .. bot:
      if g[r][bc] in {'A'..'Z'}:
        discard
      elif bc > 0 and g[r][bc-1] == '-':
        g[r][bc] = '*'
      else:
        g[r][bc] = '|'
  else:
    let br = top + node.left.actH
    drawBoundaries(g, node.left, top, left)
    drawBoundaries(g, node.right, br, left)
    for c in left .. rit:
      if g[br][c] in {'A'..'Z'}:
        discard
      elif br > 0 and g[br-1][c] == '|':
        g[br][c] = '*'
      else:
        g[br][c] = '-'

proc solveOne(caseNum: int; line: string): string =
  var pos = 0
  let root = parse(line.cstring, pos)
  computeMin(root)
  computeActual(root, root.minW, root.minH)
  let rows = root.actH + 1
  let cols = root.actW + 1
  var g = newSeqWith(rows, newString(cols))
  for r in 0 ..< rows:
    for c in 0 ..< cols:
      g[r][c] = ' '
  drawBoundaries(g, root, 0, 0)
  for c in 0 .. root.actW:
    g[root.actH][c] = '-'
  g[root.actH][0] = '*'
  g[root.actH][root.actW] = '*'
  for r in 0 .. root.actH:
    g[r][root.actW] = '|'
  g[0][root.actW] = '*'
  g[root.actH][root.actW] = '*'
  for c in 1 .. root.actW-1:
    if g[0][c] notin {'A'..'Z'}:
      g[0][c] = '-'
  for r in 1 .. root.actH-1:
    if g[r][0] notin {'A'..'Z'}:
      g[r][0] = '|'
  proc markVerts(node: Node; x, spanTo: int) =
    if node.kind == '|':
      if spanTo + node.actH >= root.actH:
        let bc = x + node.left.actW
        if bc >= 0 and bc < root.actW:
          g[root.actH][bc] = '*'
      markVerts(node.left, x, spanTo)
      markVerts(node.right, x + node.left.actW, spanTo)
    elif node.kind == '-':
      markVerts(node.left, x, spanTo)
      markVerts(node.right, x, spanTo + node.left.actH)
  proc markHoriz(node: Node; y, spanFrom: int) =
    if node.kind == '|':
      markHoriz(node.left, y, spanFrom)
      markHoriz(node.right, y, spanFrom + node.left.actW)
    elif node.kind == '-':
      if spanFrom + node.actW >= root.actW:
        let br = y + node.left.actH
        if br >= 0 and br < root.actH:
          g[br][root.actW] = '*'
      markHoriz(node.left, y, spanFrom)
      markHoriz(node.right, y + node.left.actH, spanFrom)
  markVerts(root, 0, 0)
  markHoriz(root, 0, 0)
  result = $caseNum & "\n"
  for r in 0 ..< rows:
    result.add g[r]
    result.add "\n"

proc main() =
  let input = stdin.readAll().strip().splitLines()
  let n = input[0].parseInt
  var outputBuffer = ""
  for i in 1 .. n:
    outputBuffer.add solveOne(i, input[i].strip())
  stdout.write outputBuffer

main()