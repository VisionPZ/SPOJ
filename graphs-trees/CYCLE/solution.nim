{.push checks: off.}
{.passC: "-O3".}

const pairGraphMap = "ABBCCCDEFGHIHHHJKJJJJLLLLLLLMNOPQRSTUVUWXXXXXYZYYYaaYYbcccccccccccdddedffffghijklmnoooppppq"
const uniqueGraphs = [
  "5s", "1u4", "01u4", "0a63c",
  "5a6+c", "V6a3c", "0KmNU", "1NWut3",
  "8NWvt3", "uNxcuvdo", "M1ZU4eaY", "uK43Fy692g",
  "3Ejo2bKBZTM", "mi1onaSZykk", "g73HRM6hSe6", "1Nj3wzKvS1P",
  "qPLzRtNHK+u", "ajRratNnOn2", "oyP1K1Vh5J+", "RcZtqorGu86",
  "7I7J2XZ7O3fe/", "9CJvTRPlWkLDC", "7BtVWt4OZo880", "lmm1lRLkw9LAp",
  "0daO5OyeptIAspEA", "ugp6y4tqZpmh227A", "eYDqZGviN6cncvKg", "/gfgfw/D+fn////g",
  "0dNHWjuTsnqbSALKRA", "0dGjro6ycydUzTAS5RSL", "vxE2Mcl1wY29Y+3Q/Frq", "VlbY4dSxKWrcHueWDZ3z",
  "26H5InmZWqbdM5uiblfm", "1pPdF7Q0bPrMzPHtnRZu", "/wH+B/A/g/x/H+//////", "S6ayi1LwPxcI1YZIyV1s4PM",
  "lDs1PCqzoKHYzuiyroyYtx8", "Wqkj5RmrWHSaPljMyVpnrQY", "kVu3hC07GKTnjVcNHpXG1zg", "7DErLjlvIz0Jaz1qq0XgnAI",
  "yVk6Lp1QpYjvSKhs1c4Sk5U", "Ka2hNuizYM9HnDyQx/1YHY0", "/wD/Af4H+D/D/H+f7/////8"
]

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLength = inputData.len
  while scanPos < dataLength and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var parsedValue = 0
  while scanPos < dataLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  result = parsedValue

proc decodeBase64Value(symbol: char): int =
  if symbol >= 'A' and symbol <= 'Z':
    return int(symbol) - int('A')
  if symbol >= 'a' and symbol <= 'z':
    return int(symbol) - int('a') + 26
  if symbol >= '0' and symbol <= '9':
    return int(symbol) - int('0') + 52
  if symbol == '+':
    return 62
  return 63

proc solve() =
  var inputData = ""
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add inputLine
    inputData.add ' '
  var scanPos = 0
  let vertexCount = nextInt(inputData, scanPos)
  let cycleLength = nextInt(inputData, scanPos)
  var matrix: array[17 * 17, char]
  for rowIndex in 0 ..< vertexCount:
    matrix[rowIndex * vertexCount + rowIndex] = '0'
  if cycleLength <= 4:
    let oddCount = vertexCount + (1 - (vertexCount and 1))
    let halfSpan = (oddCount - 1) div 2
    for rowIndex in 0 ..< vertexCount:
      for colIndex in rowIndex + 1 ..< vertexCount:
        let step = (rowIndex - colIndex + oddCount) mod oddCount
        if step <= halfSpan:
          matrix[rowIndex * vertexCount + colIndex] = '1'
          matrix[colIndex * vertexCount + rowIndex] = '0'
        else:
          matrix[rowIndex * vertexCount + colIndex] = '0'
          matrix[colIndex * vertexCount + rowIndex] = '1'
  else:
    let pairOffset = ((vertexCount - 5) * (vertexCount - 4)) div 2 + (cycleLength - 5)
    let graphIndex = decodeBase64Value(pairGraphMap[pairOffset])
    let packedBits = uniqueGraphs[graphIndex]
    var bitIndex = 0
    for rowIndex in 0 ..< vertexCount:
      for colIndex in rowIndex + 1 ..< vertexCount:
        let chunkValue = decodeBase64Value(packedBits[bitIndex div 6])
        let shiftAmount = 5 - (bitIndex mod 6)
        if ((chunkValue shr shiftAmount) and 1) == 1:
          matrix[rowIndex * vertexCount + colIndex] = '1'
          matrix[colIndex * vertexCount + rowIndex] = '0'
        else:
          matrix[rowIndex * vertexCount + colIndex] = '0'
          matrix[colIndex * vertexCount + rowIndex] = '1'
        inc bitIndex
  var outputBuffer = newStringOfCap(vertexCount * vertexCount * 2)
  for rowIndex in 0 ..< vertexCount:
    for colIndex in 0 ..< vertexCount:
      if colIndex > 0:
        outputBuffer.add ' '
      outputBuffer.add matrix[rowIndex * vertexCount + colIndex]
    outputBuffer.add '\n'
  stdout.write outputBuffer

solve()
