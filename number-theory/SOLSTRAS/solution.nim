{.push checks: off.}
{.passC: "-O3".}
import algorithm

const
  maxOutputLines = 1000
  maxPoolSize = 250
  maxCandidatePrime = 100000000'u64
  digitBase = 1000000000'u64
  firstDigitValue = 48
  flushBlockBytes = 1 shl 18
  tierCount = 11
  witnessCount = 168
  base64Alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"

type
  PrimePower = tuple[base: int, exponent: int]
  WitnessEntry = tuple[targetLine: int, tierIndex: int, payload: string]

const tierFactorLists: array[tierCount, seq[PrimePower]] = [
  @[(2, 4), (3, 2), (5, 1), (7, 1), (11, 1)],
  @[(2, 5), (3, 2), (5, 1), (7, 1), (11, 1)],
  @[(2, 4), (3, 2), (5, 2), (7, 1), (11, 1)],
  @[(2, 4), (3, 2), (5, 1), (7, 1), (11, 1), (13, 1)],
  @[(2, 4), (3, 2), (5, 2), (7, 1), (11, 1), (13, 1)],
  @[(2, 5), (3, 2), (5, 2), (7, 1), (11, 1), (13, 1)],
  @[(2, 4), (3, 3), (5, 2), (7, 1), (11, 1), (13, 1)],
  @[(2, 5), (3, 3), (5, 2), (7, 1), (11, 1), (13, 1)],
  @[(2, 4), (3, 2), (5, 2), (7, 1), (11, 1), (13, 1), (17, 1)],
  @[(2, 5), (3, 2), (5, 2), (7, 1), (11, 1), (13, 1), (17, 1)],
  @[(2, 5), (3, 2), (5, 1), (7, 1), (11, 1), (13, 1), (17, 1), (19, 1)]
]

const witnessTable: array[witnessCount, WitnessEntry] = [
  (2, -1, "9"),
  (3, -1, "561"),
  (5, -1, "10585"),
  (7, -1, "1729"),
  (11, -1, "488881"),
  (13, -1, "399001"),
  (17, 0, "YAMY"),
  (19, -1, "1857241"),
  (23, -1, "6189121"),
  (29, 0, "CQgRI"),
  (31, -1, "50201089"),
  (37, 0, "FiCiAC"),
  (41, 0, "EIAEo"),
  (43, 0, "6LIwB"),
  (47, 0, "LVAAF"),
  (53, 0, "C6QGT"),
  (59, 0, "wgE0IB"),
  (61, 0, "lwwtM"),
  (67, 0, "f1SZ"),
  (71, 0, "vqvYP"),
  (73, 1, "VKQBAN"),
  (79, 1, "StH0gz"),
  (83, 1, "hiRIus"),
  (89, 1, "4RDP+N"),
  (97, 2, "WkEBDAYE"),
  (101, 1, "2yj3+K"),
  (103, 2, "ChEr4RAF"),
  (107, 2, "OFg9Vh"),
  (109, 2, "xMBJSIWI"),
  (113, 2, "GKJAQSCF"),
  (127, 2, "asSq6nI"),
  (131, 3, "tT0IHBSAG"),
  (137, 3, "41DCriQQC"),
  (139, 2, "80lTg10B"),
  (149, 3, "ZBkEQB1JCE"),
  (151, 3, "jAZh/hMbC"),
  (157, 3, "QWdw6l8CAB"),
  (163, 2, "kBnbU95B"),
  (167, 3, "9UKQiR8lg"),
  (173, 3, "QCagUlyOD"),
  (179, 3, "0ABDbreKZ"),
  (181, 3, "CEYeR3VQS"),
  (191, 4, "QSaXJVpVEYB"),
  (193, 4, "9oQgVIMzgAa"),
  (197, 4, "oLOHAIVQQEi"),
  (199, 4, "XAShYRwHDJIB"),
  (211, 4, "S9kBQMcAgxC"),
  (223, 4, "nfRp4YoxAny"),
  (227, 4, "LPQxiIkBlFG"),
  (229, 4, "aDjsRApZ7jo"),
  (233, 4, "yBiuAAsMSwsK"),
  (239, 4, "B4DAEiVwKWFmC"),
  (241, 4, "JUpkBMAhEpHFD"),
  (251, 4, "9AV4NMIKApKgK"),
  (257, 4, "5yAQ0AEAuC9XI"),
  (263, 4, "JrlDqxCJIQAdS"),
  (269, 4, "Kx2S7Ci0BBWSk"),
  (271, 4, "HwMC5cPBMCl0T"),
  (277, 4, "UOBrVADEAi9pg"),
  (281, 4, "hF0yssMhgSjQsB"),
  (283, 4, "Q09jA4HMlqlXkB"),
  (293, 4, "Ukvd2kJCEVgFCR"),
  (307, 4, "skMMHeYRkFBOTB"),
  (311, 4, "BiDJA2ZdkIRBBCC"),
  (313, 4, "00wUCS+fYABiKT"),
  (317, 4, "KFicWMSN+AZZEM"),
  (331, 4, "XgPzC1ogJJ/hgJC"),
  (337, 4, "iIoib4JrzyAiLsB"),
  (347, 4, "KBMQjs8DgGGFvwB"),
  (349, 4, "QkD/JJxQjVD54R"),
  (353, 5, "A6Ig007FUWA4EVmC"),
  (359, 4, "DfXul8qTQWH0U9"),
  (367, 5, "h0pIUZWFCTJgbIcR"),
  (373, 5, "2lijgkWGYCWDbjg"),
  (379, 5, "LBhQ5PB4J6oyaEay"),
  (383, 5, "sSXSUAxCwRcAFDia"),
  (389, 5, "gxZBjmiZJlh+VC0Q"),
  (397, 5, "7nOCwIwzP4GI5CZFB"),
  (401, 5, "ep+AkxKZBGBoATeZ"),
  (409, 5, "D52Z8QqbUaCYABWBZ"),
  (419, 5, "dI5QYgKCC7pHBCAsFB"),
  (421, 5, "cpRkcAkpYICS+CgBx"),
  (431, 5, "Xc5SJWgYLdgmJgUbmB"),
  (433, 5, "+T84AB3CdBsQqXS20"),
  (439, 5, "1t9FsLZYAW1yx+GCAB"),
  (443, 5, "nFL6mKwCrG6ZQXGcC"),
  (449, 6, "bKGk63n/UwiPIIqqBG"),
  (457, 6, "mW0Ch2BWIdchPFMNJQ"),
  (461, 6, "alAOJ8yRk1GECnKmieB"),
  (463, 6, "coFYhaL3LA+ksdqCFQB"),
  (467, 5, "Gr7FRYHvGPlWpmqbI"),
  (479, 6, "KWouiLFR59HDbsG3DNG"),
  (487, 6, "8pWURRFi+BNgt8a5E2E"),
  (491, 6, "vLY6WAMOuMI1P5IAuUJ"),
  (499, 6, "aBkDgAzHa7IPmydYJNz"),
  (503, 6, "Hr5+Eqh05GuliUWQbKv"),
  (509, 6, "a9TVnGgdzgAsgXqWi3NB"),
  (521, 7, "uvR9ELMt0STowGsGyFrY"),
  (523, 7, "IoAJAuKwFDt7IJNGyTDB"),
  (541, 7, "CaMHD4NBmtdojaZ3VuAU"),
  (547, 7, "YphBjzdUEgIcyh3o2BDDB"),
  (557, 7, "eJzBXSjFHnhzjgxptF6GB"),
  (563, 7, "T9hgg+a1rTVSZJEgQywiE"),
  (569, 7, "hewtCYnmrkCm1hPZCAbEU"),
  (571, 7, "e2RAYsCuCfUCaUkQ9iZzMB"),
  (577, 7, "QcbEUv5yIzEg5Ix8wlZh6"),
  (587, 7, "9vjouGFk8aoRA53aKJgpo"),
  (593, 7, "Y9QlWZABoUlwrGKmbUuBLK"),
  (599, 7, "xJwvCkEQaQ4yVC4SrNS1Ja"),
  (601, 7, "oWQJhOBcHEPkTbhI3NMAqY"),
  (607, 7, "eOh4CrAqwLhiIk6oRilVMCB"),
  (613, 7, "5FIsFGzGVKxZOICC5vEh2UC"),
  (617, 7, "0mD2Di6BIykXycByBSL3RYE"),
  (619, 7, "mNuNU4jmsWQiLsi7pZBoxQH"),
  (631, 7, "WfsRdJkQlJuaHIxCwAjxCKR"),
  (641, 7, "4dVIMyEWkYLtZRIT2iuo8TI"),
  (643, 7, "rCFeBnfMAZ9ATgIrMOYKp+I"),
  (647, 7, "uuKKixKS6uQwJAo0dHZ7gcK"),
  (653, 7, "F4Y14rYL8glizenqUsAScliC"),
  (659, 7, "vgkGpF+H9jIOINO1LpBR9iQB"),
  (661, 7, "nvIiQKUVfoAt6hR2VhUSjjnD"),
  (673, 7, "CgRCJDn7adkLcwTIVqf+nZgB"),
  (677, 8, "icLljDmoFkmtg4mCAV+dUZXD"),
  (683, 7, "NROn5DPkRe6Q01P70mETPz6B"),
  (691, 8, "kFZpYdYFulAsOJ9WmKIAdYSKG"),
  (701, 8, "ODgMOyTiqsexhOF8DBWkEyndC"),
  (709, 8, "cKmhgGNsXglE+PgDGGbNkfBhZ"),
  (719, 8, "naArqtlgMlJRiidDBUNWsnnSa"),
  (727, 8, "RI8JC1gdFbTXujCmVBITqbEEJB"),
  (733, 8, "okvwTTE7xwyDil8MrQCDdViEmD"),
  (739, 8, "ycBHzCwmD5QkBInGit0QSh4KcD"),
  (743, 8, "DsQ9AnvbJj4gUuFoIIXHRHgYrF"),
  (751, 8, "NxEkjMGXzQ6BAVkLIdCeRccpJS"),
  (757, 8, "hLeHos/FDGBV0lYmjiDqmTyhaL"),
  (761, 8, "IZz75GArmhJHTVQnbFIApYoGS6B"),
  (769, 8, "QaCMmVXLCAFvZ4yiBIDEzOxEvUD"),
  (773, 8, "SElCH1n+QdRPT6z4D8DYhCoQCAC"),
  (787, 8, "wLAKQH+mSNUfeNViFYAV0pIjZc"),
  (797, 8, "wQ4CoiMbAmpRkMPm9g+YtXBuHgL"),
  (809, 8, "ueYtjWmWCCaHhGXMKH4y6FwL/hC"),
  (811, 8, "UXPCe8fqCt9jWCT1Qv6gihMImoC"),
  (821, 8, "Bl/73vaxMoqL1uZct2HIIJEjRzO"),
  (823, 8, "2DAljhedWoQ2wAA7/Lvqj/iDlRX"),
  (827, 9, "tfmVggMFrC0EpiJlKvj0KQcakVDE"),
  (829, 9, "kRp4WXqRCuZnP8EnEDYpQnKAlaoC"),
  (839, 9, "bMqd+4ZWgiFEMHZMA1x523ADojVH"),
  (853, 9, "Rk3WuFuBgJLBJlxxiAiZs7mIwLhr"),
  (857, 9, "qTUS8OFyA3jDToN8tBV/ogIgTr1wB"),
  (859, 9, "SZRxOY3bcYayh1gDaDaSxRUgcwfp"),
  (863, 9, "s/ZLqYJBQXKyEBKtOfIEFCBvaxacH"),
  (877, 9, "I6x0X3zE+qAtJVuJTACTCGxBMwy+W"),
  (881, 9, "LeVcwi/I3VEhjzULhLQIDKqOTMeaS"),
  (883, 9, "gdIkWkgsNMomQngrDJitZKFIAJ6ZRB"),
  (887, 9, "fX4l/0zoIRONBQLVeUhIrdrRw5MzAB"),
  (907, 9, "LAfXx1IhAA9ChxoQIXUGGR400hhiWB"),
  (911, 9, "/KeutBLUgYZeKSK0kbNWZNNwKbPxYH"),
  (919, 9, "HOH9xUeg94M/hfr8JofGA0kT8INkAC"),
  (929, 9, "oE3TPxB8H2nOCUwDRrJVxH34AgcAlr"),
  (937, 9, "HNpknM4kCiBXagzsSdFQkA4WnU3qEIB"),
  (941, 9, "UG6Qnbssora49OjESqC8IrVByOhKoiC"),
  (947, 9, "G+KEAkVMSix2zkDsibj1xTGnRaEWWg"),
  (953, 9, "mqLgIoIAA0DE7ppvGaOsgLP+j0LmItD"),
  (967, 9, "6pj11tF4J6VBOAOQGXmQCaKRnjHYSeC"),
  (971, 9, "dbnnMg14R2VW9d3AKLyWD0OIwIvZpUJ"),
  (977, 9, "IlCChYlJTyvpqTiGiJoBgDCHoY0EZ8y"),
  (983, 9, "PEY6PoSl4S+QVJg5ODGeGddMtC5MUmSD"),
  (991, 9, "X04NVYW0QBG9IfCneHns/ZRawKSBHBV"),
  (997, 9, "lD7VpX5BmHQAIyq2h7b9A2CbIwMHFSwF")
]

proc modPow(baseValue, exponentValue, modulusValue: uint64): uint64 =
  var resultValue = 1'u64 mod modulusValue
  var powerValue = baseValue mod modulusValue
  var remaining = exponentValue
  while remaining > 0'u64:
    if (remaining and 1'u64) == 1'u64:
      resultValue = (resultValue * powerValue) mod modulusValue
    powerValue = (powerValue * powerValue) mod modulusValue
    remaining = remaining shr 1
  return resultValue

proc isPrimeSmall(candidate: uint64): bool =
  if candidate < 2'u64:
    return false
  const trialPrimes = [2'u64, 3'u64, 5'u64, 7'u64, 11'u64, 13'u64, 17'u64, 19'u64, 23'u64, 29'u64, 31'u64, 37'u64]
  for trial in trialPrimes:
    if candidate == trial:
      return true
    if candidate mod trial == 0'u64:
      return false
  var oddPart = candidate - 1'u64
  var shiftCount = 0
  while (oddPart and 1'u64) == 0'u64:
    oddPart = oddPart shr 1
    inc shiftCount
  for trial in [2'u64, 7'u64, 61'u64]:
    if trial >= candidate:
      break
    var current = modPow(trial, oddPart, candidate)
    if current == 1'u64 or current == candidate - 1'u64:
      continue
    var compositeFlag = true
    for roundIndex in 1 ..< shiftCount:
      current = (current * current) mod candidate
      if current == candidate - 1'u64:
        compositeFlag = false
        break
    if compositeFlag:
      return false
  return true

proc collectDivisors(factorList: seq[PrimePower], factorIndex: int, currentValue: uint64, targetList: var seq[uint64]) =
  if factorIndex == factorList.len:
    targetList.add(currentValue)
    return
  let factorBase = uint64(factorList[factorIndex].base)
  let maxExponent = factorList[factorIndex].exponent
  var powerValue = 1'u64
  for step in 0 .. maxExponent:
    collectDivisors(factorList, factorIndex + 1, currentValue * powerValue, targetList)
    powerValue = powerValue * factorBase

proc buildTierPrimes(tierIndex: int): seq[uint64] =
  let factorList = tierFactorLists[tierIndex]
  var smoothModulus = 1'u64
  for pair in factorList:
    for step in 0 ..< pair.exponent:
      smoothModulus = smoothModulus * uint64(pair.base)
  var divisorList: seq[uint64] = @[]
  collectDivisors(factorList, 0, 1'u64, divisorList)
  var primeList: seq[uint64] = @[]
  for divisorValue in divisorList:
    let candidate = divisorValue + 1'u64
    if candidate < maxCandidatePrime and smoothModulus mod candidate != 0'u64 and isPrimeSmall(candidate):
      primeList.add(candidate)
  sort(primeList, cmp)
  return primeList

proc multiplyBigBySmall(digits: var seq[uint32], factor: uint64) =
  var carry = 0'u64
  for limbIndex in 0 ..< digits.len:
    let product = uint64(digits[limbIndex]) * factor + carry
    digits[limbIndex] = uint32(product mod digitBase)
    carry = product div digitBase
  while carry > 0'u64:
    digits.add(uint32(carry mod digitBase))
    carry = carry div digitBase

proc appendBigInt(outputBuffer: var string, digits: seq[uint32], paddedChunk: var string) =
  let lastIndex = digits.len - 1
  outputBuffer.add($digits[lastIndex])
  for limbIndex in countdown(lastIndex - 1, 0):
    var rem = digits[limbIndex]
    for charPos in countdown(8, 0):
      paddedChunk[charPos] = char(firstDigitValue + int(rem mod 10'u32))
      rem = rem div 10'u32
    outputBuffer.add(paddedChunk)

proc flushIfNeeded(outputBuffer: var string) =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc main() =
  var base64Lookup: array[128, int]
  for charIndex in 0 ..< 128:
    base64Lookup[charIndex] = -1
  for valueIndex in 0 ..< base64Alphabet.len:
    base64Lookup[ord(base64Alphabet[valueIndex])] = valueIndex

  var tierCache: array[tierCount, seq[uint64]]
  var tierBuilt: array[tierCount, bool]
  var outputBuffer = newStringOfCap(flushBlockBytes + 1024)
  var paddedChunk = newString(9)
  var digits: seq[uint32] = @[]
  var witnessCursor = 0

  for lineNumber in 1 .. maxOutputLines:
    if witnessCursor < witnessCount and witnessTable[witnessCursor].targetLine == lineNumber:
      let entry = witnessTable[witnessCursor]
      inc witnessCursor
      if entry.tierIndex < 0:
        outputBuffer.add(entry.payload)
      else:
        if not tierBuilt[entry.tierIndex]:
          tierCache[entry.tierIndex] = buildTierPrimes(entry.tierIndex)
          tierBuilt[entry.tierIndex] = true
        let primeList = tierCache[entry.tierIndex]
        var startIndex = 0
        let minPrime = uint64(entry.targetLine)
        while startIndex < primeList.len and primeList[startIndex] <= minPrime:
          inc startIndex
        digits.setLen(1)
        digits[0] = 1'u32
        let encoded = entry.payload
        for chunkIndex in 0 ..< encoded.len:
          let bits = base64Lookup[ord(encoded[chunkIndex])]
          for bitOffset in 0 ..< 6:
            if (bits and (1 shl bitOffset)) != 0:
              let poolOffset = chunkIndex * 6 + bitOffset
              if poolOffset < maxPoolSize and startIndex + poolOffset < primeList.len:
                multiplyBigBySmall(digits, primeList[startIndex + poolOffset])
        appendBigInt(outputBuffer, digits, paddedChunk)
    else:
      outputBuffer.add('0')
    outputBuffer.add('\n')
    flushIfNeeded(outputBuffer)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

main()
