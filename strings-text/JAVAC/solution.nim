{.push checks: off.}
{.passC: "-O3".}

import strutils

proc isJava(identifier: string): bool =
  if identifier.len == 0:
    return false
  if identifier[0] notin {'a'..'z'}:
    return false
  for c in identifier:
    if c notin {'a'..'z', 'A'..'Z'}:
      return false
  return true

proc isCpp(identifier: string): bool =
  if identifier.len == 0:
    return false
  if identifier[0] == '_' or identifier[^1] == '_':
    return false
  var previousUnderscore = false
  for c in identifier:
    if c notin {'a'..'z', '_'}:
      return false
    if c == '_':
      if previousUnderscore:
        return false
      previousUnderscore = true
    else:
      previousUnderscore = false
  return true

proc toCpp(identifier: string): string =
  result = ""
  for c in identifier:
    if c in {'A'..'Z'}:
      result.add('_')
      result.add(chr(ord(c) - ord('A') + ord('a')))
    else:
      result.add(c)

proc toJava(identifier: string): string =
  result = ""
  var capitalizeNext = false
  for c in identifier:
    if c == '_':
      capitalizeNext = true
    else:
      if capitalizeNext:
        result.add(chr(ord(c) - ord('a') + ord('A')))
        capitalizeNext = false
      else:
        result.add(c)

var line = ""
while stdin.readLine(line):
  if isJava(line):
    echo toCpp(line)
  elif isCpp(line):
    echo toJava(line)
  else:
    echo "Error!"