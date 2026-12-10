import strutils
let tokens = stdin.readAll.splitWhitespace
var position = 1
var output = ""
for _ in 0 ..< parseInt(tokens[0]):
  let level = int64(parseInt(tokens[position]))
  position += 1
  output.add $((level * (level + 2) * (2 * level + 1)) div 8)
  output.add '\n'
stdout.write output
