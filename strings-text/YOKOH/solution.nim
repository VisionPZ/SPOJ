{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const alphabetSize = 26
const maxNameLength = 20
const maxRuleSymbols = 10
const maxRules = 50
const zeroDigit = 48
const flushBlockBytes = 1 shl 16

let inputData = stdin.readAll()

var scanPos = 0

proc nextLine(data: string, pos: var int): string =
  var start = pos
  while pos < data.len and data[pos] != '\n':
    inc pos
  result = data[start ..< pos]
  if pos < data.len:
    inc pos

proc trimLine(text: string): string =
  var first = 0
  var last = text.len
  while first < last and (text[first] == ' ' or text[first] == '\t' or text[first] == '\r'):
    inc first
  while last > first and (text[last - 1] == ' ' or text[last - 1] == '\t' or text[last - 1] == '\r'):
    dec last
  result = text[first ..< last]

proc nextMeaningful(data: string, pos: var int): string =
  while pos < data.len:
    let trimmed = trimLine(nextLine(data, pos))
    if trimmed.len > 0:
      return trimmed
  result = ""

proc firstInt(text: string, pos: var int): int =
  while pos < text.len and (text[pos] < '0' or text[pos] > '9'):
    inc pos
  var value = 0
  while pos < text.len and text[pos] >= '0' and text[pos] <= '9':
    value = value * 10 + (int(text[pos]) - zeroDigit)
    inc pos
  value

var ruleLeft: array[maxRules, int]
var ruleRight: array[maxRules, string]
var ruleCount = 0

var nullable: array[alphabetSize, bool]
var unitReach: array[alphabetSize, array[alphabetSize, bool]]
var bestValue: array[alphabetSize, array[maxNameLength + 1, string]]
var bestKnown: array[alphabetSize, array[maxNameLength + 1, bool]]
var prefixNullable: array[maxRules, array[maxRuleSymbols + 2, bool]]
var charString: array[128, string]
var ruleValue: array[maxRules, array[maxRuleSymbols + 1, array[maxNameLength + 1, string]]]
var ruleKnown: array[maxRules, array[maxRuleSymbols + 1, array[maxNameLength + 1, bool]]]
var baseValue: array[maxRules, array[maxRuleSymbols + 1, string]]
var baseKnown: array[maxRules, array[maxRuleSymbols + 1, bool]]

template consider(value, known: untyped, left, part: untyped) =
  block:
    let leftText = left
    let partText = part
    if not known:
      value = leftText & partText
      known = true
    else:
      var better = false
      var decided = false
      for i in 0 ..< leftText.len:
        if leftText[i] != value[i]:
          better = leftText[i] < value[i]
          decided = true
          break
      if not decided:
        for i in 0 ..< partText.len:
          if partText[i] != value[leftText.len + i]:
            better = partText[i] < value[leftText.len + i]
            decided = true
            break
      if better:
        value = leftText & partText

proc ruleBase(index, totalLength: int) =
  let rhs = ruleRight[index]
  for row in 1 .. rhs.len:
    let symbol = rhs[row - 1]
    let isTerminal = symbol < 'A' or symbol > 'Z'
    let nonterminal = int(symbol) - int('A')
    var value = ""
    var known = false
    for a in 1 ..< totalLength:
      var left = ""
      var leftKnown = true
      if row == 1:
        leftKnown = false
      else:
        left = ruleValue[index][row - 1][a]
        leftKnown = ruleKnown[index][row - 1][a]
      if not leftKnown:
        continue
      let b = totalLength - a
      var partValue = ""
      var partKnown = true
      if isTerminal:
        if b == 1:
          partValue = charString[int(symbol)]
        else:
          partKnown = false
      else:
        partValue = bestValue[nonterminal][b]
        partKnown = bestKnown[nonterminal][b]
      if partKnown:
        consider(value, known, left, partValue)
    baseValue[index][row] = value
    baseKnown[index][row] = known

proc ruleChain(index, totalLength: int, allowSameLength, store: bool): string =
  let rhs = ruleRight[index]
  var previous = ""
  var previousKnown = false
  for row in 1 .. rhs.len:
    let symbol = rhs[row - 1]
    let isTerminal = symbol < 'A' or symbol > 'Z'
    let nonterminal = int(symbol) - int('A')
    var value = ""
    var known = false
    if baseKnown[index][row]:
      value = baseValue[index][row]
      known = true
    if previousKnown:
      if isTerminal:
        discard
      elif nullable[nonterminal]:
        consider(value, known, previous, "")
    if prefixNullable[index][row - 1]:
      var partValue = ""
      var partKnown = true
      if isTerminal:
        if totalLength == 1:
          partValue = charString[int(symbol)]
        else:
          partKnown = false
      elif not allowSameLength:
        partKnown = false
      else:
        partValue = bestValue[nonterminal][totalLength]
        partKnown = bestKnown[nonterminal][totalLength]
      if partKnown:
        consider(value, known, "", partValue)
    if store:
      ruleValue[index][row][totalLength] = value
      ruleKnown[index][row][totalLength] = known
    previous = value
    previousKnown = known
  result = previous

for c in 'a' .. 'z':
  charString[int(c)] = $c

var outputBuffer = ""

while true:
  let header = nextMeaningful(inputData, scanPos)
  if header.len == 0:
    break
  var headerPos = 0
  let declaredCount = firstInt(header, headerPos)
  let lengthLimit = firstInt(header, headerPos)
  if declaredCount == 0 and lengthLimit == 0:
    break
  ruleCount = 0
  for _ in 0 ..< declaredCount:
    let line = nextMeaningful(inputData, scanPos)
    let lhs = int(line[0]) - int('A')
    var rhs = ""
    if line.len > 2:
      rhs = line[2 ..< line.len]
    var duplicate = false
    for earlier in 0 ..< ruleCount:
      if ruleLeft[earlier] == lhs and ruleRight[earlier] == rhs:
        duplicate = true
        break
    if not duplicate:
      ruleLeft[ruleCount] = lhs
      ruleRight[ruleCount] = rhs
      inc ruleCount
  for letter in 0 ..< alphabetSize:
    nullable[letter] = false
  var changed = true
  while changed:
    changed = false
    for index in 0 ..< ruleCount:
      let lhs = ruleLeft[index]
      if nullable[lhs]:
        continue
      var allNullable = true
      for symbol in ruleRight[index]:
        if symbol < 'A' or symbol > 'Z' or not nullable[int(symbol) - int('A')]:
          allNullable = false
          break
      if allNullable:
        nullable[lhs] = true
        changed = true
  for index in 0 ..< ruleCount:
    let rhs = ruleRight[index]
    prefixNullable[index][0] = true
    for position in 0 ..< rhs.len:
      let symbol = rhs[position]
      prefixNullable[index][position + 1] =
        prefixNullable[index][position] and
        symbol >= 'A' and symbol <= 'Z' and nullable[int(symbol) - int('A')]
  for source in 0 ..< alphabetSize:
    for target in 0 ..< alphabetSize:
      unitReach[source][target] = source == target
  for index in 0 ..< ruleCount:
    let rhs = ruleRight[index]
    for position in 0 ..< rhs.len:
      let symbol = rhs[position]
      if symbol < 'A' or symbol > 'Z':
        continue
      var onlyThis = true
      for other in 0 ..< rhs.len:
        if other == position:
          continue
        let neighbour = rhs[other]
        if neighbour < 'A' or neighbour > 'Z' or not nullable[int(neighbour) - int('A')]:
          onlyThis = false
          break
      if onlyThis:
        unitReach[ruleLeft[index]][int(symbol) - int('A')] = true
  for via in 0 ..< alphabetSize:
    for source in 0 ..< alphabetSize:
      if unitReach[source][via]:
        for target in 0 ..< alphabetSize:
          if unitReach[via][target]:
            unitReach[source][target] = true
  for letter in 0 ..< alphabetSize:
    for used in 0 .. maxNameLength:
      bestKnown[letter][used] = false
      bestValue[letter][used] = ""
    if nullable[letter]:
      bestKnown[letter][0] = true
  for totalLength in 1 .. lengthLimit:
    var candidateValue: array[alphabetSize, string]
    var candidateKnown: array[alphabetSize, bool]
    for letter in 0 ..< alphabetSize:
      candidateKnown[letter] = false
    for index in 0 ..< ruleCount:
      ruleBase(index, totalLength)
      let value = ruleChain(index, totalLength, false, false)
      let lhs = ruleLeft[index]
      if value.len > 0:
        if not candidateKnown[lhs] or value < candidateValue[lhs]:
          candidateValue[lhs] = value
          candidateKnown[lhs] = true
    for letter in 0 ..< alphabetSize:
      var known = false
      var value = ""
      for target in 0 ..< alphabetSize:
        if unitReach[letter][target] and candidateKnown[target]:
          if not known or candidateValue[target] < value:
            value = candidateValue[target]
            known = true
      bestKnown[letter][totalLength] = known
      bestValue[letter][totalLength] = value
    for index in 0 ..< ruleCount:
      discard ruleChain(index, totalLength, true, true)
  let startSymbol = int('S') - int('A')
  if lengthLimit == 0:
    if not nullable[startSymbol]:
      outputBuffer.add '-'
  elif bestKnown[startSymbol][lengthLimit]:
    outputBuffer.add bestValue[startSymbol][lengthLimit]
  else:
    outputBuffer.add '-'
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
