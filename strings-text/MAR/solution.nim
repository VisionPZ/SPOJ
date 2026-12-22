{.push checks: off.}
{.passC: "-O3".}

const
  FlushBlockBytes = 1 shl 18
  ProcessedDigits = "abcdefghij"
  DecimalDigits = "0123456789"
  TernaryInput = "012"
  TernaryOutput = "xyz"
  TernaryCarry = "abc"
  BinaryProcessed = "ab"
  BinaryActive = "uv"
  BinaryAll = "uvab"
  CompareSeps = "ELG"

var
  outputBuffer = newStringOfCap(FlushBlockBytes + 4096)
  taskRules: seq[string]

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendInt(value: int) =
  var digits: array[16, char]
  var count = 0
  var remaining = value
  if remaining == 0:
    digits[0] = '0'
    count = 1
  else:
    while remaining > 0:
      let nextRemaining = remaining div 10
      digits[count] = char(ord('0') + (remaining - nextRemaining * 10))
      inc count
      remaining = nextRemaining
  for idx in countdown(count - 1, 0):
    outputBuffer.add(digits[idx])

proc emitTaskRules() =
  appendInt(taskRules.len)
  outputBuffer.add('\n')
  for ruleText in taskRules:
    outputBuffer.add(ruleText)
    outputBuffer.add('\n')
  if outputBuffer.len >= FlushBlockBytes:
    flushOutput()
  taskRules.setLen(0)

proc addRule(pattern: string, replacement: string) =
  taskRules.add(pattern & "->" & replacement)

proc repeatChar(ch: char, count: int): string =
  result = newStringOfCap(count)
  for _ in 0 ..< count:
    result.add(ch)

proc buildBracketRules() =
  addRule("()", "a")
  addRule("(a)", "a")
  addRule("aa", "a")
  addRule("aw", "w")
  addRule("wa", "w")
  addRule("ww", "w")
  addRule("(", "w")
  addRule(")", "w")
  addRule("w", "WRONG")
  addRule("a", "RIGHT")

proc buildAdditionRules() =
  let passChars = ProcessedDigits & DecimalDigits & "+"
  for ch in passChars:
    addRule($'u' & $ch, $ch & $'u')
  addRule("u@", "@U")
  for ch in passChars:
    addRule($'q' & $ch, $ch & $'q')
  addRule("q@", "@Q")
  addRule("QQ", "Q")
  addRule("Uk", "kU")
  addRule("Qk", "kQ")
  addRule("UQ", "QU")
  addRule("Uy", "yU")
  addRule("Qy", "QU")
  addRule(repeatChar('U', 10), "k")
  for digitIdx in 0..9:
    addRule($ProcessedDigits[digitIdx] & "r", "r" & $DecimalDigits[digitIdx])
  addRule("+r", "r+")
  addRule("r", "")
  addRule("=?", "t@")
  for ch in ProcessedDigits:
    addRule($ch & "t", "t" & $ch)
  for digitIdx in 0..9:
    addRule($DecimalDigits[digitIdx] & "t",
            "s" & $ProcessedDigits[digitIdx] & "q" & repeatChar('u', digitIdx))
  addRule("+t", "t+")
  for digitIdx in 0..9:
    addRule($DecimalDigits[digitIdx] & "s", "s" & $DecimalDigits[digitIdx])
  addRule("+s", "t+")
  addRule("t", "")
  addRule("s", "")
  for digitIdx in countdown(9, 0):
    addRule("Q" & repeatChar('U', digitIdx), "w" & $DecimalDigits[digitIdx])
  addRule("@kw", "t@y")
  addRule("@w", "t@")
  addRule("@y", "r=1")
  addRule("@", "r=")

proc buildReverseRules() =
  for letterIdx in 0..25:
    let letter = char(ord('A') + letterIdx)
    let d0 = letterIdx mod 3
    let d1 = (letterIdx div 3) mod 3
    let d2 = (letterIdx div 9) mod 3
    addRule($letter & "e", "e" & $TernaryInput[d2] & $TernaryInput[d1] & $TernaryInput[d0])
  addRule("?", "e|")
  addRule("e", "")
  for carryCh in TernaryCarry:
    for outCh in TernaryOutput:
      addRule($carryCh & $outCh, $outCh & $carryCh)
  for idx in 0..2:
    addRule($TernaryCarry[idx], $TernaryOutput[idx])
  for idx in 0..2:
    addRule($TernaryInput[idx] & "|", "|" & $TernaryCarry[idx])
  addRule("|", "d")
  for letterIdx in 0..25:
    let letter = char(ord('A') + letterIdx)
    let d0 = letterIdx mod 3
    let d1 = (letterIdx div 3) mod 3
    let d2 = (letterIdx div 9) mod 3
    addRule("d" & $TernaryOutput[d0] & $TernaryOutput[d1] & $TernaryOutput[d2],
            $letter & "d")
  addRule("d", "")

proc buildBinaryToUnaryRules() =
  addRule("z0", "0zz")
  addRule("z1", "1zz")
  addRule("1", "z")
  addRule("0", "")

proc buildSortRules() =
  for highIdx in 1..25:
    let highChar = char(ord('A') + highIdx)
    for lowIdx in 0 ..< highIdx:
      let lowChar = char(ord('A') + lowIdx)
      addRule($highChar & $lowChar, $lowChar & $highChar)
  addRule("?", "")

proc buildGcdRules() =
  addRule("u@", "@u")
  addRule("v@", "@v")
  addRule("@", "!")
  for digitIdx in 0..9:
    let doubled = 2 * digitIdx
    let carryChar = if doubled >= 10: "A" else: "D"
    addRule($DecimalDigits[digitIdx] & "D", carryChar & $DecimalDigits[doubled mod 10])
  for digitIdx in 0..9:
    let doubled = 2 * digitIdx + 1
    let carryChar = if doubled >= 10: "A" else: "D"
    addRule($DecimalDigits[digitIdx] & "A", carryChar & $DecimalDigits[doubled mod 10])
  addRule("D", "")
  addRule("A", "1")
  addRule("!u", "D!")
  addRule("!v", "A!")
  addRule("!", "")

  addRule("=?", "p:,")
  for digitIdx in 0..9:
    let nextCarry = if (digitIdx mod 2) == 1: "o" else: "e"
    addRule("e" & $DecimalDigits[digitIdx], $DecimalDigits[digitIdx div 2] & nextCarry)
  for digitIdx in 0..9:
    let shifted = digitIdx + 10
    let nextCarry = if (shifted mod 2) == 1: "o" else: "e"
    addRule("o" & $DecimalDigits[digitIdx], $DecimalDigits[shifted div 2] & nextCarry)
  addRule("e:", "p:u")
  addRule("o:", "p:v")
  for digitIdx in 0..9:
    addRule($DecimalDigits[digitIdx] & "p", "p" & $DecimalDigits[digitIdx])
  addRule("_p", "_z")
  addRule("p", "z")
  addRule("z0", "z")
  addRule("_z:", "p:#")
  addRule("z:", "")
  addRule("z", "e")

  addRule("Bu", "B")
  addRule("Bv", "B")
  addRule("Ba", "B")
  addRule("Bb", "B")
  addRule("B;", "C")
  addRule("CK", "uC")
  addRule("C", "@")

  addRule("aS", "Sa")
  addRule("bS", "Sb")
  addRule("uS", "Pa")
  addRule("vS", "Tb")
  for ch in BinaryActive:
    addRule($ch & "P", "P" & $ch)
    addRule($ch & "T", "T" & $ch)
  addRule("WP", "fW")
  addRule("WT", "iW")
  addRule("XP", "iW")
  addRule("XT", "lW")
  for ch in BinaryProcessed:
    addRule($ch & "f", "f" & $ch)
    addRule($ch & "i", "i" & $ch)
    addRule($ch & "l", "l" & $ch)
  addRule("uf", "da")
  addRule("vf", "db")
  addRule("ui", "rb")
  addRule("vi", "da")
  addRule("ul", "ra")
  addRule("vl", "rb")
  for ch in BinaryProcessed:
    addRule("d" & $ch, $ch & "d")
    addRule("r" & $ch, $ch & "r")
  addRule("dWS", "WS")
  addRule("rWS", "iWS")
  addRule("dW", "WJ")
  addRule("rW", "XJ")
  addRule("XS", "iWS")
  for ch in BinaryAll:
    addRule("J" & $ch, $ch & "J")
  addRule("J;", "S;")
  addRule("WS", "U_O")
  addRule("Oa", "uO")
  addRule("Ob", "vO")
  addRule("O;", ";")
  addRule("aU", "Uu")
  addRule("bU", "Uv")
  addRule("uU", "Uu")
  addRule("vU", "Uv")
  addRule("U", "Z")
  addRule("Zu", "Z")
  addRule("Z", "")

  addRule("ha", "uh")
  addRule("hb", "vh")
  addRule("hu", "uh")
  addRule("hv", "vh")
  addRule("h;", "|;")
  addRule("uH", "HM")
  addRule("vH", "HN")
  for ch in BinaryActive:
    addRule("M" & $ch, $ch & "M")
    addRule("N" & $ch, $ch & "N")
  addRule("M|", "|u")
  addRule("N|", "|v")
  addRule("Fu", "uF")
  addRule("Fv", "vF")
  addRule("F|", "_")
  addRule("H", "F")

  addRule("ac", "ca")
  addRule("bc", "cb")
  addRule("uc", "ma")
  addRule("vc", "nb")
  for ch in BinaryActive:
    addRule($ch & "m", "m" & $ch)
    addRule($ch & "n", "n" & $ch)
  for sep in CompareSeps:
    addRule($sep & "m", "%" & $sep)
    addRule($sep & "n", "&" & $sep)
  for ch in BinaryProcessed:
    addRule($ch & "%", "%" & $ch)
    addRule($ch & "&", "&" & $ch)
  addRule("u%", "ax")
  addRule("v&", "bx")
  addRule("u&", "ay")
  addRule("v%", "bw")
  addRule("%", "k")
  addRule("&", "k")
  addRule("ka", "uk")
  addRule("kb", "vk")
  addRule("ku", "uk")
  addRule("kv", "vk")
  for sep in CompareSeps:
    addRule("k" & $sep, "Hh")
  for ch in BinaryProcessed:
    addRule("x" & $ch, $ch & "x")
    addRule("y" & $ch, $ch & "y")
    addRule("w" & $ch, $ch & "w")
  for sep in CompareSeps:
    addRule("x" & $sep, $sep & "Y")
    addRule("y" & $sep, "LY")
    addRule("w" & $sep, "GY")
  for ch in BinaryAll:
    addRule("Y" & $ch, $ch & "Y")
  addRule("Y;", "c;")
  for sep in CompareSeps:
    addRule($sep & "c", "q" & $sep)
  addRule("aq", "qa")
  addRule("bq", "qb")
  addRule("uq", "uV")
  addRule("vq", "vV")
  addRule("Va", "uV")
  addRule("Vb", "vV")
  for sep in CompareSeps:
    addRule("V" & $sep, "Wg")
  addRule("ga", "ug")
  addRule("gb", "vg")
  addRule("gu", "ug")
  addRule("gv", "vg")
  addRule("g;", "S;")
  addRule("q", "Q")
  addRule("Qa", "uQ")
  addRule("Qb", "vQ")
  addRule("QE", "B")
  addRule("QL", "Hh")
  addRule("QG", "Wg")

  addRule("#", "_")
  addRule(",", ";")

  addRule("u$", "$u")
  addRule("v$", "$v")
  addRule("_$", "E")
  addRule("us", "su")
  addRule("vs", "sv")
  addRule("u_s", "_t")
  addRule("v_s", "v_")
  addRule("tu", "ut")
  addRule("tv", "vt")
  addRule("t;", ";K")
  addRule("u;", "s;")
  addRule("u_", "_")
  addRule("v;", "$vc;")

proc solve() =
  taskRules = newSeqOfCap[string](350)
  buildBracketRules()
  emitTaskRules()
  buildAdditionRules()
  emitTaskRules()
  buildReverseRules()
  emitTaskRules()
  buildBinaryToUnaryRules()
  emitTaskRules()
  buildSortRules()
  emitTaskRules()
  buildGcdRules()
  emitTaskRules()
  flushOutput()

solve()
{.pop.}
