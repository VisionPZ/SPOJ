{.push checks: off.}
{.passC: "-O3".}

const pairGraphMap = "ABBCCCDEFGHIHHHJKJJJJLLLLLLLMNOPQRSTUUUUUUVWXYYYYYYYYYYZZZZZZZZZZZaaaaaabcdefghijklmnopqrst"
const uniqueGraphs = [
  "5s", "1u4", "01u4", "0a63c",
  "5a6+c", "V6a3c", "0KmNU", "1NWut3",
  "8NWvt3", "uNxcuvdo", "M1ZU4eaY", "uK43Fy692g",
  "M26AqtvENf1", "mi1onaSZykk", "g73HRM6hSe6", "1Nj3wzKvS1P",
  "qPLzRtNHK+u", "ajRratNnOn2", "oyP1K1Vh5J+", "pwx9JVyiQlN",
  "7I7J2XZ7O3fe/", "5YPplLNah2eW6", "U5OpSrhsrY6nA", "lmm1lRLkw9LAp",
  "0daO5OyeptIAspEA", "0dNHWjuTsnqbSALKRA", "0dGjro6ycydUzTAS5RSL", "0dOjro6ydyfUzTACxRSK",
  "0dOjro7ycyfU7TACxRSI", "0dOrpo6ycydUzTBS5ZCL", "51FD5batLPEYizxV7sZy", "kdOjpo6zcydYvSAi9xTD",
  "cdAt5Rz2hxNS9FS+LTWl", "VNMys5G0Ks/U4UiYU12HjgQ", "Twd8YVS2uE1x1wWvdiK0boo", "PUNeQtxGOUflH7KGzyq3brU",
  "+ijroXZXWW7LrPWXbrq/d78", "+yDpLdZTWdvjhfWV5to9Vz8", "6eDrKdZXWXrLrPWZa7+1X68", "OzjjKVZXuHLa7PUVZr63Pz8",
  "8yi7KXZV0XjNrPWfbr6dd78", "6yjrKdZVeXrJqfCvY7elZ60", "6yjrodJ3WXrLrPWdbr4/Xu0", "+ijrKXZXG27LrPWXbjq9d78",
  "6yK7KdZVWXjPrPWda76Vd68", "/wD/Af4H+D/D/H+f7/////8"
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
