{.push checks: off.}
{.passC: "-O3".}

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

discard inputData.len
stdout.write "GoodBye Kam0L Bhai\n"
