# SPLIT — Split Windows (SPOJ)

<https://www.spoj.com/problems/SPLIT/>

## Problem

A window splits into sub-windows along vertical (`|`) or horizontal (`-`) division, forming a binary tree. The preorder traversal of that tree is given as a single string. Draw the minimum-sized character grid of the window layout. The grid uses letters for undivided window labels, `*` for corners where two or three boundaries meet, `-` for horizontal edges and `|` for vertical edges, with spaces inside.

**Input:** One integer `N`, then `N` lines each holding the preorder traversal of one window tree. Each traversal contains uppercase letters (leaf labels, each distinct) and the characters `|` and `-` for splits. Leaves hold uppercase A–Z; interior nodes use `|` (left–right split) or `-` (top–bottom split). The traversal visits root, left subtree, then right subtree.

**Output:** For each case, print its 1-based number on one line, then the grid on the following lines. The grid is one more row and one more column than the model dimensions to show the outermost boundaries.

| Constraint | Value |
|---|---|
| Leaves | 1 to 26 |
| Time limit | 1 000 ms |
| Memory | 10 000 KB |
| Source | ACM Mid-Central USA 2001 |

**Sample input:**
```
3
|-MCR
|-|-ABC-D|E-FG-P-|Q|RST
-|-|ABC|D-E|FG|P|-Q-RST
```

**Sample output:**
```
1
M-R-*
| | |
C-* |
| | |
*-*-*
2
A-C-P-----*
| | |     |
B-* |     |
| | |     |
D-*-Q-R-S-*
|   | | | |
E-F-* | | |
| | T-*-*-*
| G-*     |
| | |     |
*-*-*-----*
3
A-B-D-E---*
| | | |   |
C-*-* F-G-*
|   | | | |
P---Q-*T*-*
|   |  |  |
|   R--*  |
|   |  |  |
|   S--*  |
|   |  |  |
*---*--*--*
```

## Idea

Draw the tree on a grid. Each leaf is a 2×2 block of characters (one for its label and one for each of its three remaining corners). A split stitches two blocks together edge-to-edge and adds a shared boundary line of dashes or bars. The smallest grid that respects every leaf's 2×2 minimum is built bottom-up.

The algorithm is recursive: compute minimum dimensions, then stretch proportions top-down, then paint the grid by overlaying boundaries from parent nodes onto child corners.

A naive approach would pad each leaf to a fixed 3×3 block, but the shared-boundary model saves one row or column per split and keeps the grid tight.

## Why It Works

1. A leaf window has interior 1×1. With half-character borders on all four sides, its total model size is 2×2.
2. For a vertical split `|`, the sum of the two widths gives the parent width, and the taller of the two heights gives the parent height.
3. For a horizontal split `-`, the sum of the two heights gives the parent height, and the wider of the two widths gives the parent width.
4. When a split's two children have different minimums in the shared dimension, the shorter one is stretched by a ceiling proportion: `ceil(a * total / (a + b))` for the first (top/left) child, the remainder for the second. This preserves the integer character grid.
5. The rendering paints leaf labels first, then adds split boundaries (`|` and `-` lines). Where a vertical and a horizontal boundary meet, the cell becomes `*`. The root frame (bottom row and right column) is drawn last.

The stretching step guarantees that every leaf has at least 2 columns and 2 rows, which the problem requires, and the paint order lets parent boundaries overwrite leaf corners where they meet.

## Code

```
proc parse(s: cstring; pos: var int): Node =
  let ch = s[pos]
  inc pos
  result = Node(kind: ch)
  if ch notin {'A'..'Z'}:
    result.left = parse(s, pos)
    result.right = parse(s, pos)
```

Parse the preorder traversal into a binary tree. A letter makes a leaf; `|` or `-` makes an interior node with two children. The pointer `pos` advances through the string as subtrees are consumed.

```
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
```

Bottom‑up pass that computes each node's minimum model dimensions. Leaves are always 2×2. A `|` adds widths and takes the taller height; a `-` adds heights and takes the wider width.

```
proc computeActual(node: Node; w, h: int) =
  node.actW = w
  node.actH = h
  if node.kind in {'A'..'Z'}: return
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
```

Top‑down stretching. Each node receives its actual width and height from its parent (the root gets its own minimums). A split distributes the span proportionally, rounding the first child up and giving the second the remainder.

```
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
```

Paint a leaf inside its minimum bounding box. The label occupies the top‑left corner. Top and bottom edges get dashes; left edge gets bars. The right edge is drawn only for interior rows (at least three rows tall).

```
proc drawBoundaries(g: var seq[string]; node: Node; top, left: int) =
  ...
  if node.kind == '|':
    let bc = left + node.left.actW
    drawBoundaries(g, node.left, top, left)
    drawBoundaries(g, node.right, top, bc)
    for r in top .. bot:
      if g[r][bc] in {'A'..'Z'}: discard
      elif bc > 0 and g[r][bc-1] == '-': g[r][bc] = '*'
      else: g[r][bc] = '|'
  else:
    let br = top + node.left.actH
    drawBoundaries(g, node.left, top, left)
    drawBoundaries(g, node.right, br, left)
    for c in left .. rit:
      if g[br][c] in {'A'..'Z'}: discard
      elif br > 0 and g[br-1][c] == '|': g[br][c] = '*'
      else: g[br][c] = '-'
```

Recursive boundary painter. Children are painted first (so their leaf content sits below the split boundaries). Then the split boundary overwrites child corners that are not labels. Where a vertical boundary meets a horizontal boundary at an adjacent cell (`bc-1` has `-` for a `|` line, or `br-1` has `|` for a `-` line), the cell becomes `*`.

After `drawBoundaries` finishes, a separate post‑pass walks the tree to mark intersections of internal boundaries with the outer frame (bottom row and right column) as `*`.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Parse | O(L) | O(L) |
| Compute minimums | O(L) | O(1) |
| Stretch | O(L) | O(1) |
| Paint boundaries | O(L × A) | O(A) |
| Outer‑frame fix‑up | O(L) | O(1) |

Total: O(L × A) time and O(A) space, where L is the tree node count and A is the grid area (proportional to leaf count squared in the worst case). The naive approach of treating every leaf as a fixed 3×3 block without shared boundaries would produce a grid roughly twice as large.