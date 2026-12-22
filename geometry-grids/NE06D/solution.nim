{.push checks: off.}
{.passC: "-O3".}

import math
import algorithm
import strutils

const flushBlockBytes = 1 shl 17
const angleEpsilon = 1.0e-9
const distanceEpsilon = 1.0e-7
const twoPi = 2.0 * PI
const infiniteDistance = 1.0e100

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc skipSpace(data: string, pos: var int) =
  while pos < data.len and data[pos] <= ' ':
    inc pos

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    inc pos
  var negative = false
  if pos < data.len and data[pos] == '-':
    negative = true
    inc pos
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + (int(data[pos]) - 48)
    inc pos
  if negative:
    return -value
  return value

type
  Rect = object
    x1, y1, x2, y2: float
  Arc = object
    cx, cy, a0, a1: float
    rectIndex: int
  Edge = object
    to: int
    weight: float
  NodePos = object
    x, y: float
  HeapItem = object
    dist: float
    node: int
  Entry = tuple[angle: float, nodeId: int]
  Interval = tuple[lo, hi: float]

var radius = 0.0
var rects: seq[Rect]
var arcs: seq[Arc]
var nodePositions: seq[NodePos]
var adjacency: seq[seq[Edge]]
var arcEntries: seq[seq[Entry]]
var arcBlocked: seq[seq[Interval]]

proc pointRectDistance(px, py: float, rect: Rect): float =
  var dx = 0.0
  if px < rect.x1: dx = rect.x1 - px
  elif px > rect.x2: dx = px - rect.x2
  var dy = 0.0
  if py < rect.y1: dy = rect.y1 - py
  elif py > rect.y2: dy = py - rect.y2
  return sqrt(dx * dx + dy * dy)

proc pointSegmentDistance(px, py, ax, ay, bx, by: float): float =
  let vx = bx - ax
  let vy = by - ay
  let wx = px - ax
  let wy = py - ay
  let lengthSquared = vx * vx + vy * vy
  var t = 0.0
  if lengthSquared > 0.0:
    t = (wx * vx + wy * vy) / lengthSquared
  if t < 0.0: t = 0.0
  elif t > 1.0: t = 1.0
  let dx = px - (ax + t * vx)
  let dy = py - (ay + t * vy)
  return sqrt(dx * dx + dy * dy)

proc crossValue(ax, ay, bx, by: float): float =
  return ax * by - ay * bx

proc segmentsIntersect(ax, ay, bx, by, cx, cy, dx, dy: float): bool =
  let first = crossValue(bx - ax, by - ay, cx - ax, cy - ay)
  let second = crossValue(bx - ax, by - ay, dx - ax, dy - ay)
  let third = crossValue(dx - cx, dy - cy, ax - cx, ay - cy)
  let fourth = crossValue(dx - cx, dy - cy, bx - cx, by - cy)
  return ((first > 0 and second < 0) or (first < 0 and second > 0)) and
         ((third > 0 and fourth < 0) or (third < 0 and fourth > 0))

proc segmentSegmentDistance(ax, ay, bx, by, cx, cy, dx, dy: float): float =
  if segmentsIntersect(ax, ay, bx, by, cx, cy, dx, dy):
    return 0.0
  result = pointSegmentDistance(ax, ay, cx, cy, dx, dy)
  var candidate = pointSegmentDistance(bx, by, cx, cy, dx, dy)
  if candidate < result: result = candidate
  candidate = pointSegmentDistance(cx, cy, ax, ay, bx, by)
  if candidate < result: result = candidate
  candidate = pointSegmentDistance(dx, dy, ax, ay, bx, by)
  if candidate < result: result = candidate

proc segmentRectDistance(ax, ay, bx, by: float, rect: Rect): float =
  if ax >= rect.x1 and ax <= rect.x2 and ay >= rect.y1 and ay <= rect.y2:
    return 0.0
  if bx >= rect.x1 and bx <= rect.x2 and by >= rect.y1 and by <= rect.y2:
    return 0.0
  result = segmentSegmentDistance(ax, ay, bx, by, rect.x1, rect.y1, rect.x2, rect.y1)
  var candidate = segmentSegmentDistance(ax, ay, bx, by, rect.x2, rect.y1, rect.x2, rect.y2)
  if candidate < result: result = candidate
  candidate = segmentSegmentDistance(ax, ay, bx, by, rect.x2, rect.y2, rect.x1, rect.y2)
  if candidate < result: result = candidate
  candidate = segmentSegmentDistance(ax, ay, bx, by, rect.x1, rect.y2, rect.x1, rect.y1)
  if candidate < result: result = candidate

proc compareFloat(first, second: float): int =
  if first < second: return -1
  if first > second: return 1
  return 0

proc normalizeAngle(angle: float): float =
  result = angle
  while result < 0.0: result += twoPi
  while result >= twoPi: result -= twoPi

proc angleInArc(angle: float, arc: Arc): bool =
  let base = normalizeAngle(angle)
  for shift in [-twoPi, 0.0, twoPi]:
    if base + shift >= arc.a0 - angleEpsilon and base + shift <= arc.a1 + angleEpsilon:
      return true
  return false

proc clampToArc(angle: float, arc: Arc): float =
  let base = normalizeAngle(angle)
  for shift in [-twoPi, 0.0, twoPi]:
    let candidate = base + shift
    if candidate >= arc.a0 - angleEpsilon and candidate <= arc.a1 + angleEpsilon:
      if candidate < arc.a0: return arc.a0
      if candidate > arc.a1: return arc.a1
      return candidate
  return arc.a0

proc nodeClear(x, y: float): bool =
  for rect in rects:
    if pointRectDistance(x, y, rect) < radius - distanceEpsilon:
      return false
  return true

proc segmentClear(ax, ay, bx, by: float): bool =
  for rect in rects:
    if segmentRectDistance(ax, ay, bx, by, rect) < radius - distanceEpsilon:
      return false
  return true

proc addPlainNode(x, y: float): int =
  nodePositions.add NodePos(x: x, y: y)
  adjacency.add @[]
  return nodePositions.len - 1

proc addArcNode(arcIndex: int, angle: float): int =
  let arc = arcs[arcIndex]
  let x = arc.cx + radius * cos(angle)
  let y = arc.cy + radius * sin(angle)
  let nodeId = addPlainNode(x, y)
  arcEntries[arcIndex].add (angle: angle, nodeId: nodeId)
  return nodeId

proc addEdge(first, second: int, weight: float) =
  adjacency[first].add Edge(to: second, weight: weight)
  adjacency[second].add Edge(to: first, weight: weight)

proc pointDistance(ax, ay, bx, by: float): float =
  let dx = ax - bx
  let dy = ay - by
  return sqrt(dx * dx + dy * dy)

proc addPointCircleTangents(px, py: float, pointNode: int) =
  for arcIndex in 0 ..< arcs.len:
    let arc = arcs[arcIndex]
    let dx = px - arc.cx
    let dy = py - arc.cy
    let dist = sqrt(dx * dx + dy * dy)
    if dist < radius - distanceEpsilon:
      continue
    if dist <= radius + distanceEpsilon:
      let angle = arctan2(dy, dx)
      if angleInArc(angle, arc):
        let clamped = clampToArc(angle, arc)
        let nodeId = addArcNode(arcIndex, clamped)
        addEdge(pointNode, nodeId, 0.0)
    else:
      let baseAngle = arctan2(dy, dx)
      let spread = arccos(radius / dist)
      for sign in [-1.0, 1.0]:
        let angle = baseAngle + sign * spread
        if angleInArc(angle, arc):
          let clamped = clampToArc(angle, arc)
          let tx = arc.cx + radius * cos(clamped)
          let ty = arc.cy + radius * sin(clamped)
          if nodeClear(tx, ty) and segmentClear(px, py, tx, ty):
            let nodeId = addArcNode(arcIndex, clamped)
            addEdge(pointNode, nodeId, pointDistance(px, py, tx, ty))

proc tryTangent(arcI: int, tx1, ty1: float, arcJ: int, tx2, ty2: float) =
  let arcA = arcs[arcI]
  let arcB = arcs[arcJ]
  let angleA = arctan2(ty1 - arcA.cy, tx1 - arcA.cx)
  let angleB = arctan2(ty2 - arcB.cy, tx2 - arcB.cx)
  if not angleInArc(angleA, arcA): return
  if not angleInArc(angleB, arcB): return
  let clampedA = clampToArc(angleA, arcA)
  let clampedB = clampToArc(angleB, arcB)
  let ax = arcA.cx + radius * cos(clampedA)
  let ay = arcA.cy + radius * sin(clampedA)
  let bx = arcB.cx + radius * cos(clampedB)
  let by = arcB.cy + radius * sin(clampedB)
  if not nodeClear(ax, ay): return
  if not nodeClear(bx, by): return
  if not segmentClear(ax, ay, bx, by): return
  let nodeA = addArcNode(arcI, clampedA)
  let nodeB = addArcNode(arcJ, clampedB)
  addEdge(nodeA, nodeB, pointDistance(ax, ay, bx, by))

proc addCircleCircleTangents(arcI, arcJ: int) =
  let arcA = arcs[arcI]
  let arcB = arcs[arcJ]
  let dx = arcB.cx - arcA.cx
  let dy = arcB.cy - arcA.cy
  let dist = sqrt(dx * dx + dy * dy)
  if dist < 1.0e-12: return
  let ux = dx / dist
  let uy = dy / dist
  let px = -uy
  let py = ux
  for sign in [-1.0, 1.0]:
    let nx = sign * px
    let ny = sign * py
    tryTangent(arcI, arcA.cx + radius * nx, arcA.cy + radius * ny,
               arcJ, arcB.cx + radius * nx, arcB.cy + radius * ny)
  if dist >= 2.0 * radius - distanceEpsilon:
    let ratio = 2.0 * radius / dist
    let spread = sqrt(max(0.0, 1.0 - ratio * ratio))
    for sign in [-1.0, 1.0]:
      let nx = ratio * ux + sign * spread * px
      let ny = ratio * uy + sign * spread * py
      tryTangent(arcI, arcA.cx + radius * nx, arcA.cy + radius * ny,
                 arcJ, arcB.cx - radius * nx, arcB.cy - radius * ny)

proc addArcLineTangents(arcIndex: int, lineStartX, lineStartY,
                        lineEndX, lineEndY: float,
                        endpointFirst, endpointSecond: int) =
  let arc = arcs[arcIndex]
  let lineDx = lineEndX - lineStartX
  let lineDy = lineEndY - lineStartY
  let lineLength = sqrt(lineDx * lineDx + lineDy * lineDy)
  if lineLength < 1.0e-12: return
  let ux = lineDx / lineLength
  let uy = lineDy / lineLength
  let nx = -uy
  let ny = ux
  let signedDist = (arc.cx - lineStartX) * nx + (arc.cy - lineStartY) * ny
  if abs(abs(signedDist) - radius) > distanceEpsilon: return
  let footX = arc.cx - signedDist * nx
  let footY = arc.cy - signedDist * ny
  let angle = arctan2(footY - arc.cy, footX - arc.cx)
  if not angleInArc(angle, arc): return
  let clamped = clampToArc(angle, arc)
  let tx = arc.cx + radius * cos(clamped)
  let ty = arc.cy + radius * sin(clamped)
  if not nodeClear(tx, ty): return
  var arcNode = -1
  if endpointFirst >= 0 and segmentClear(tx, ty, nodePositions[endpointFirst].x,
                                          nodePositions[endpointFirst].y):
    if arcNode < 0:
      arcNode = addArcNode(arcIndex, clamped)
    addEdge(arcNode, endpointFirst,
            pointDistance(tx, ty, nodePositions[endpointFirst].x,
                          nodePositions[endpointFirst].y))
  if endpointSecond >= 0 and segmentClear(tx, ty, nodePositions[endpointSecond].x,
                                          nodePositions[endpointSecond].y):
    if arcNode < 0:
      arcNode = addArcNode(arcIndex, clamped)
    addEdge(arcNode, endpointSecond,
            pointDistance(tx, ty, nodePositions[endpointSecond].x,
                          nodePositions[endpointSecond].y))

proc addPointLineEdges(px, py: float, pointNode: int,
                       lineStartX, lineStartY, lineEndX, lineEndY: float,
                       endpointFirst, endpointSecond: int) =
  let lineDx = lineEndX - lineStartX
  let lineDy = lineEndY - lineStartY
  let lineLength = sqrt(lineDx * lineDx + lineDy * lineDy)
  if lineLength < 1.0e-12: return
  let nx = -lineDy / lineLength
  let ny = lineDx / lineLength
  if abs((px - lineStartX) * nx + (py - lineStartY) * ny) > distanceEpsilon: return
  for endpoint in [endpointFirst, endpointSecond]:
    if endpoint >= 0 and segmentClear(px, py, nodePositions[endpoint].x,
                                      nodePositions[endpoint].y):
      addEdge(pointNode, endpoint,
              pointDistance(px, py, nodePositions[endpoint].x,
                            nodePositions[endpoint].y))

proc blockedIntervalsForRect(arcIndex: int, rectIndex: int): seq[Interval] =
  let arc = arcs[arcIndex]
  let rect = rects[rectIndex]
  var events = newSeq[float]()
  for corner in [(rect.x1, rect.y1), (rect.x2, rect.y1),
                 (rect.x2, rect.y2), (rect.x1, rect.y2)]:
    let dx = arc.cx - corner[0]
    let dy = arc.cy - corner[1]
    let dist = sqrt(dx * dx + dy * dy)
    if dist < 1.0e-12: continue
    if dist > 2.0 * radius + distanceEpsilon: continue
    let midX = (arc.cx + corner[0]) / 2.0
    let midY = (arc.cy + corner[1]) / 2.0
    let halfLength = sqrt(max(0.0, radius * radius - (dist / 2.0) * (dist / 2.0)))
    let dirX = -(corner[1] - arc.cy) / dist
    let dirY = (corner[0] - arc.cx) / dist
    events.add normalizeAngle(arctan2(midY + halfLength * dirY - arc.cy,
                                      midX + halfLength * dirX - arc.cx))
    events.add normalizeAngle(arctan2(midY - halfLength * dirY - arc.cy,
                                      midX - halfLength * dirX - arc.cx))
  let bottomY = rect.y1 - radius
  let rightX = rect.x2 + radius
  let topY = rect.y2 + radius
  let leftX = rect.x1 - radius
  for line in [(rect.x1, bottomY, rect.x2, bottomY),
               (rightX, rect.y1, rightX, rect.y2),
               (rect.x1, topY, rect.x2, topY),
               (leftX, rect.y1, leftX, rect.y2)]:
    let lineDx = line[2] - line[0]
    let lineDy = line[3] - line[1]
    let lineLength = sqrt(lineDx * lineDx + lineDy * lineDy)
    if lineLength < 1.0e-12: continue
    let ux = lineDx / lineLength
    let uy = lineDy / lineLength
    let nx = -uy
    let ny = ux
    let signedDist = (arc.cx - line[0]) * nx + (arc.cy - line[1]) * ny
    let absDist = abs(signedDist)
    if absDist > radius + distanceEpsilon: continue
    let footX = arc.cx - signedDist * nx
    let footY = arc.cy - signedDist * ny
    if absDist >= radius - distanceEpsilon:
      events.add normalizeAngle(arctan2(footY - arc.cy, footX - arc.cx))
    else:
      let halfLength = sqrt(max(0.0, radius * radius - absDist * absDist))
      events.add normalizeAngle(arctan2(footY + halfLength * uy - arc.cy,
                                        footX + halfLength * ux - arc.cx))
      events.add normalizeAngle(arctan2(footY - halfLength * uy - arc.cy,
                                        footX - halfLength * ux - arc.cx))
  var blocked = newSeq[Interval]()
  if events.len == 0:
    let midAngle = (arc.a0 + arc.a1) / 2.0
    let mx = arc.cx + radius * cos(midAngle)
    let my = arc.cy + radius * sin(midAngle)
    if pointRectDistance(mx, my, rect) < radius - distanceEpsilon:
      blocked.add (arc.a0, arc.a1)
    return blocked
  sort(events, compareFloat)
  var uniqueEvents = newSeq[float]()
  for eventAngle in events:
    if uniqueEvents.len == 0 or abs(eventAngle - uniqueEvents[^1]) > 1.0e-12:
      uniqueEvents.add eventAngle
  for index in 0 ..< uniqueEvents.len:
    let startAngle = uniqueEvents[index]
    let endAngle = if index + 1 < uniqueEvents.len: uniqueEvents[index + 1]
                   else: uniqueEvents[0] + twoPi
    let midAngle = (startAngle + endAngle) / 2.0
    let mx = arc.cx + radius * cos(midAngle)
    let my = arc.cy + radius * sin(midAngle)
    if pointRectDistance(mx, my, rect) < radius - distanceEpsilon:
      for shift in [-twoPi, 0.0, twoPi]:
        let lo = max(startAngle + shift, arc.a0)
        let hi = min(endAngle + shift, arc.a1)
        if hi > lo:
          blocked.add (lo, hi)
  return blocked

proc intervalBlocked(arcIndex: int, lo, hi: float): bool =
  for interval in arcBlocked[arcIndex]:
    if interval.hi > lo + angleEpsilon and interval.lo < hi - angleEpsilon:
      return true
  return false

proc compareEntries(first, second: Entry): int =
  if first.angle < second.angle: return -1
  if first.angle > second.angle: return 1
  return 0

proc heapPush(heap: var seq[HeapItem], item: HeapItem) =
  heap.add item
  var index = heap.len - 1
  while index > 0:
    let parent = (index - 1) div 2
    if heap[parent].dist <= heap[index].dist: break
    swap(heap[parent], heap[index])
    index = parent

proc heapPop(heap: var seq[HeapItem]): HeapItem =
  result = heap[0]
  heap[0] = heap[heap.len - 1]
  heap.setLen(heap.len - 1)
  var index = 0
  while true:
    let left = 2 * index + 1
    let right = 2 * index + 2
    var smallest = index
    if left < heap.len and heap[left].dist < heap[smallest].dist:
      smallest = left
    if right < heap.len and heap[right].dist < heap[smallest].dist:
      smallest = right
    if smallest == index: break
    swap(heap[smallest], heap[index])
    index = smallest

proc shortestDistance(startNode, targetNode: int): float =
  var distances = newSeq[float](nodePositions.len)
  for index in 0 ..< distances.len:
    distances[index] = infiniteDistance
  distances[startNode] = 0.0
  var heap = newSeq[HeapItem]()
  heapPush(heap, HeapItem(dist: 0.0, node: startNode))
  while heap.len > 0:
    let item = heapPop(heap)
    if item.dist > distances[item.node] + 1.0e-12: continue
    if item.node == targetNode: return item.dist
    for edge in adjacency[item.node]:
      let candidate = item.dist + edge.weight
      if candidate < distances[edge.to] - 1.0e-12:
        distances[edge.to] = candidate
        heapPush(heap, HeapItem(dist: candidate, node: edge.to))
  return distances[targetNode]

proc solveCase(radiusValue: float, rectList: seq[Rect],
               ax, ay, bx, by: float): float =
  radius = radiusValue
  rects = rectList
  arcs = @[]
  for rectIndex in 0 ..< rects.len:
    let rect = rects[rectIndex]
    arcs.add Arc(cx: rect.x1, cy: rect.y1, a0: PI, a1: 1.5 * PI, rectIndex: rectIndex)
    arcs.add Arc(cx: rect.x2, cy: rect.y1, a0: 1.5 * PI, a1: twoPi, rectIndex: rectIndex)
    arcs.add Arc(cx: rect.x2, cy: rect.y2, a0: 0.0, a1: 0.5 * PI, rectIndex: rectIndex)
    arcs.add Arc(cx: rect.x1, cy: rect.y2, a0: 0.5 * PI, a1: PI, rectIndex: rectIndex)
  nodePositions = @[]
  adjacency = @[]
  arcEntries = @[]
  for arcIndex in 0 ..< arcs.len:
    arcEntries.add @[]
  arcBlocked = @[]
  for arcIndex in 0 ..< arcs.len:
    var blocked = newSeq[Interval]()
    for rectIndex in 0 ..< rects.len:
      if arcs[arcIndex].rectIndex == rectIndex: continue
      blocked.add blockedIntervalsForRect(arcIndex, rectIndex)
    arcBlocked.add blocked
  let startNode = addPlainNode(ax, ay)
  let targetNode = addPlainNode(bx, by)
  if segmentClear(ax, ay, bx, by):
    addEdge(startNode, targetNode, pointDistance(ax, ay, bx, by))
  addPointCircleTangents(ax, ay, startNode)
  addPointCircleTangents(bx, by, targetNode)
  var endpointIds = newSeq[seq[int]](arcs.len)
  for arcIndex in 0 ..< arcs.len:
    let arc = arcs[arcIndex]
    var firstId = -1
    var secondId = -1
    let firstX = arc.cx + radius * cos(arc.a0)
    let firstY = arc.cy + radius * sin(arc.a0)
    if nodeClear(firstX, firstY):
      firstId = addArcNode(arcIndex, arc.a0)
    let secondX = arc.cx + radius * cos(arc.a1)
    let secondY = arc.cy + radius * sin(arc.a1)
    if nodeClear(secondX, secondY):
      secondId = addArcNode(arcIndex, arc.a1)
    endpointIds[arcIndex] = @[firstId, secondId]
  for rectIndex in 0 ..< rects.len:
    let rect = rects[rectIndex]
    let base = rectIndex * 4
    if endpointIds[base][1] >= 0 and endpointIds[base + 1][0] >= 0 and
       segmentClear(rect.x1, rect.y1 - radius, rect.x2, rect.y1 - radius):
      addEdge(endpointIds[base][1], endpointIds[base + 1][0], rect.x2 - rect.x1)
    if endpointIds[base + 1][1] >= 0 and endpointIds[base + 2][0] >= 0 and
       segmentClear(rect.x2 + radius, rect.y1, rect.x2 + radius, rect.y2):
      addEdge(endpointIds[base + 1][1], endpointIds[base + 2][0], rect.y2 - rect.y1)
    if endpointIds[base + 2][1] >= 0 and endpointIds[base + 3][0] >= 0 and
       segmentClear(rect.x2, rect.y2 + radius, rect.x1, rect.y2 + radius):
      addEdge(endpointIds[base + 2][1], endpointIds[base + 3][0], rect.x2 - rect.x1)
    if endpointIds[base + 3][1] >= 0 and endpointIds[base][0] >= 0 and
       segmentClear(rect.x1 - radius, rect.y2, rect.x1 - radius, rect.y1):
      addEdge(endpointIds[base + 3][1], endpointIds[base][0], rect.y2 - rect.y1)
  for arcI in 0 ..< arcs.len:
    for arcJ in arcI + 1 ..< arcs.len:
      addCircleCircleTangents(arcI, arcJ)
  for arcIndex in 0 ..< arcs.len:
    for rectIndex in 0 ..< rects.len:
      if arcs[arcIndex].rectIndex == rectIndex: continue
      let rect = rects[rectIndex]
      let base = rectIndex * 4
      addArcLineTangents(arcIndex, rect.x1, rect.y1 - radius, rect.x2, rect.y1 - radius,
                         endpointIds[base][1], endpointIds[base + 1][0])
      addArcLineTangents(arcIndex, rect.x2 + radius, rect.y1, rect.x2 + radius, rect.y2,
                         endpointIds[base + 1][1], endpointIds[base + 2][0])
      addArcLineTangents(arcIndex, rect.x2, rect.y2 + radius, rect.x1, rect.y2 + radius,
                         endpointIds[base + 2][1], endpointIds[base + 3][0])
      addArcLineTangents(arcIndex, rect.x1 - radius, rect.y2, rect.x1 - radius, rect.y1,
                         endpointIds[base + 3][1], endpointIds[base][0])
      addPointLineEdges(ax, ay, startNode, rect.x1, rect.y1 - radius, rect.x2, rect.y1 - radius,
                        endpointIds[base][1], endpointIds[base + 1][0])
      addPointLineEdges(ax, ay, startNode, rect.x2 + radius, rect.y1, rect.x2 + radius, rect.y2,
                        endpointIds[base + 1][1], endpointIds[base + 2][0])
      addPointLineEdges(ax, ay, startNode, rect.x2, rect.y2 + radius, rect.x1, rect.y2 + radius,
                        endpointIds[base + 2][1], endpointIds[base + 3][0])
      addPointLineEdges(ax, ay, startNode, rect.x1 - radius, rect.y2, rect.x1 - radius, rect.y1,
                        endpointIds[base + 3][1], endpointIds[base][0])
      addPointLineEdges(bx, by, targetNode, rect.x1, rect.y1 - radius, rect.x2, rect.y1 - radius,
                        endpointIds[base][1], endpointIds[base + 1][0])
      addPointLineEdges(bx, by, targetNode, rect.x2 + radius, rect.y1, rect.x2 + radius, rect.y2,
                        endpointIds[base + 1][1], endpointIds[base + 2][0])
      addPointLineEdges(bx, by, targetNode, rect.x2, rect.y2 + radius, rect.x1, rect.y2 + radius,
                        endpointIds[base + 2][1], endpointIds[base + 3][0])
      addPointLineEdges(bx, by, targetNode, rect.x1 - radius, rect.y2, rect.x1 - radius, rect.y1,
                        endpointIds[base + 3][1], endpointIds[base][0])
  for arcIndex in 0 ..< arcs.len:
    var sorted = arcEntries[arcIndex]
    if sorted.len < 2: continue
    sort(sorted, compareEntries)
    for index in 0 ..< sorted.len - 1:
      let lo = sorted[index]
      let hi = sorted[index + 1]
      if hi.angle - lo.angle > 0.0:
        if not intervalBlocked(arcIndex, lo.angle, hi.angle):
          addEdge(lo.nodeId, hi.nodeId, radius * (hi.angle - lo.angle))
      else:
        addEdge(lo.nodeId, hi.nodeId, 0.0)
  return shortestDistance(startNode, targetNode)

var outputBuffer = ""
while true:
  skipSpace(inputData, scanPos)
  if scanPos >= inputData.len: break
  let radiusValue = float(nextInt(inputData, scanPos))
  let rectCount = nextInt(inputData, scanPos)
  let ax = float(nextInt(inputData, scanPos))
  let ay = float(nextInt(inputData, scanPos))
  let bx = float(nextInt(inputData, scanPos))
  let by = float(nextInt(inputData, scanPos))
  var rectList = newSeq[Rect](rectCount)
  for index in 0 ..< rectCount:
    rectList[index] = Rect(x1: float(nextInt(inputData, scanPos)),
                           y1: float(nextInt(inputData, scanPos)),
                           x2: float(nextInt(inputData, scanPos)),
                           y2: float(nextInt(inputData, scanPos)))
  let answer = solveCase(radiusValue, rectList, ax, ay, bx, by)
  if answer >= infiniteDistance * 0.5:
    outputBuffer.add "no solution\n"
  else:
    outputBuffer.add formatFloat(answer, ffDecimal, 6)
    outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
outputBuffer.setLen 0
