{.push checks: off.}
{.passC: "-O3".}

const modulus: uint64 = 1000000007'u64
const maxDegree = 20
const maxModulus = 1000000
const bitWordCount = (maxModulus + 63) shr 6
const groupCount = 4
const bucketCount = 256
const batchLimit = 32
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

proc modPow(baseVal: uint64, exponentVal: uint64): uint64 =
  var base = baseVal mod modulus
  var exponent = exponentVal
  var product: uint64 = 1'u64
  while exponent > 0'u64:
    if (exponent and 1'u64) == 1'u64:
      product = (product * base) mod modulus
    base = (base * base) mod modulus
    exponent = exponent shr 1
  result = product

proc nextUint64(inputData: string, scanPos: var int): uint64 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let digit = ord(inputData[scanPos]) - firstDigitValue
    if digit >= 0 and digit <= 9:
      break
    scanPos += 1
  var value: uint64 = 0'u64
  while scanPos < totalLen:
    let digit = ord(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10'u64 + uint64(digit)
    scanPos += 1
  result = value

proc computeElementary(powerSums: array[maxDegree + 1, uint64],
                       targetDegree: int,
                       inverseTable: array[maxDegree + 1, uint64]): uint64 =
  var elementary: array[maxDegree + 1, uint64]
  elementary[0] = 1'u64
  for degree in 1 .. targetDegree:
    var total: uint64 = 0'u64
    for index in 1 .. degree:
      let term = (elementary[degree - index] * powerSums[index]) mod modulus
      if (index and 1) == 1:
        total += term
        if total >= modulus:
          total -= modulus
      else:
        if total >= term:
          total -= term
        else:
          total = total + modulus - term
    elementary[degree] = (total * inverseTable[degree]) mod modulus
  result = elementary[targetDegree]

proc main() =
  var inverseTable: array[maxDegree + 1, uint64]
  for degree in 1 .. maxDegree:
    inverseTable[degree] = modPow(uint64(degree), modulus - 2'u64)

  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add('\n')

  var scanPos = 0
  let caseCount = int(nextUint64(inputData, scanPos))
  var sideCounts = newSeq[uint64](caseCount)
  var targetDegrees = newSeq[int](caseCount)
  var startValues = newSeq[uint64](caseCount)
  var multipliers = newSeq[uint64](caseCount)
  var increments = newSeq[uint64](caseCount)
  var moduli = newSeq[int](caseCount)
  var answers = newSeq[uint64](caseCount)

  for caseIdx in 0 ..< caseCount:
    sideCounts[caseIdx] = nextUint64(inputData, scanPos)
    targetDegrees[caseIdx] = int(nextUint64(inputData, scanPos))
    startValues[caseIdx] = nextUint64(inputData, scanPos)
    multipliers[caseIdx] = nextUint64(inputData, scanPos)
    increments[caseIdx] = nextUint64(inputData, scanPos)
    moduli[caseIdx] = int(nextUint64(inputData, scanPos))

  var seenWords = newSeq[uint64](bitWordCount)
  var sequenceValues = newSeq[uint32](maxModulus + 5)
  var tailMasks = newSeq[uint32](maxModulus)
  var prefixMasks = newSeq[uint32](maxModulus)
  var suffixMasks = newSeq[uint32](maxModulus)
  var tailBuckets: array[groupCount, array[bucketCount, array[maxDegree, uint64]]]
  var prefixBuckets: array[groupCount, array[bucketCount, array[maxDegree, uint64]]]
  var suffixBuckets: array[groupCount, array[bucketCount, array[maxDegree, uint64]]]
  var previousMaxMod = 0

  var batchStart = 0
  while batchStart < caseCount:
    let batchLen = min(batchLimit, caseCount - batchStart)
    if previousMaxMod > 0:
      for valueIdx in 0 ..< previousMaxMod:
        tailMasks[valueIdx] = 0'u32
        prefixMasks[valueIdx] = 0'u32
        suffixMasks[valueIdx] = 0'u32
      for groupIdx in 0 ..< groupCount:
        for maskVal in 0 ..< bucketCount:
          for powerIdx in 0 ..< maxDegree:
            tailBuckets[groupIdx][maskVal][powerIdx] = 0'u64
            prefixBuckets[groupIdx][maskVal][powerIdx] = 0'u64
            suffixBuckets[groupIdx][maskVal][powerIdx] = 0'u64

    var cycleMults: array[batchLimit, uint64]
    var batchDegrees: array[batchLimit, int]
    var batchMaxMod = 0
    var batchMaxDegree = 0

    for localIdx in 0 ..< batchLen:
      let caseIdx = batchStart + localIdx
      let sideCount = sideCounts[caseIdx]
      let targetDegree = targetDegrees[caseIdx]
      let modValue = moduli[caseIdx]
      if uint64(targetDegree) > sideCount or modValue <= 1:
        answers[caseIdx] = 0'u64
        batchDegrees[localIdx] = 0
        continue

      batchDegrees[localIdx] = targetDegree
      if targetDegree > batchMaxDegree:
        batchMaxDegree = targetDegree
      if modValue > batchMaxMod:
        batchMaxMod = modValue

      let wordCount = (modValue + 63) shr 6
      for wordIdx in 0 ..< wordCount:
        seenWords[wordIdx] = 0'u64

      let mult = multipliers[caseIdx]
      let inc = increments[caseIdx]
      let modU64 = uint64(modValue)
      var current = startValues[caseIdx] mod modU64
      var walkedLen = 0
      while uint64(walkedLen) < sideCount:
        let currInt = int(current)
        let wordIdx = currInt shr 6
        let bitMask = 1'u64 shl (currInt and 63)
        if (seenWords[wordIdx] and bitMask) != 0'u64:
          break
        seenWords[wordIdx] = seenWords[wordIdx] or bitMask
        sequenceValues[walkedLen] = uint32(currInt)
        walkedLen += 1
        current = (mult * current + inc) mod modU64

      let caseBit = 1'u32 shl localIdx
      if uint64(walkedLen) == sideCount:
        cycleMults[localIdx] = 0'u64
        for posIdx in 0 ..< walkedLen:
          let val = int(sequenceValues[posIdx])
          tailMasks[val] = tailMasks[val] or caseBit
      else:
        let repeatVal = uint32(current)
        var tailLen = 0
        while sequenceValues[tailLen] != repeatVal:
          tailLen += 1
        let cycleLen = walkedLen - tailLen
        let remainingSides = sideCount - uint64(tailLen)
        let cycleMult = remainingSides div uint64(cycleLen)
        let extraCount = int(remainingSides mod uint64(cycleLen))
        cycleMults[localIdx] = cycleMult
        for posIdx in 0 ..< tailLen:
          let val = int(sequenceValues[posIdx])
          tailMasks[val] = tailMasks[val] or caseBit
        for posIdx in 0 ..< extraCount:
          let val = int(sequenceValues[tailLen + posIdx])
          prefixMasks[val] = prefixMasks[val] or caseBit
        for posIdx in extraCount ..< cycleLen:
          let val = int(sequenceValues[tailLen + posIdx])
          suffixMasks[val] = suffixMasks[val] or caseBit

    let usedGroups = (batchLen + 7) shr 3
    if batchMaxDegree > 0 and batchMaxMod > 1:
      var powers: array[maxDegree, uint64]
      for valueIdx in 1 ..< batchMaxMod:
        let tMask = tailMasks[valueIdx]
        let pMask = prefixMasks[valueIdx]
        let sMask = suffixMasks[valueIdx]
        if (tMask or pMask or sMask) == 0'u32:
          continue
        let baseVal = uint64(valueIdx)
        var runningPower = baseVal
        for powerIdx in 0 ..< batchMaxDegree:
          powers[powerIdx] = runningPower
          runningPower = (runningPower * baseVal) mod modulus
        for groupIdx in 0 ..< usedGroups:
          let shiftBits = groupIdx shl 3
          let tailKey = int((tMask shr shiftBits) and 255'u32)
          if tailKey != 0:
            for powerIdx in 0 ..< batchMaxDegree:
              tailBuckets[groupIdx][tailKey][powerIdx] += powers[powerIdx]
          let prefixKey = int((pMask shr shiftBits) and 255'u32)
          if prefixKey != 0:
            for powerIdx in 0 ..< batchMaxDegree:
              prefixBuckets[groupIdx][prefixKey][powerIdx] += powers[powerIdx]
          let suffixKey = int((sMask shr shiftBits) and 255'u32)
          if suffixKey != 0:
            for powerIdx in 0 ..< batchMaxDegree:
              suffixBuckets[groupIdx][suffixKey][powerIdx] += powers[powerIdx]

    var tailSums: array[batchLimit, array[maxDegree, uint64]]
    var prefixSums: array[batchLimit, array[maxDegree, uint64]]
    var suffixSums: array[batchLimit, array[maxDegree, uint64]]

    for groupIdx in 0 ..< usedGroups:
      let baseLocal = groupIdx shl 3
      for maskVal in 1 ..< bucketCount:
        if tailBuckets[groupIdx][maskVal][0] != 0'u64:
          for bitIdx in 0 ..< 8:
            if (maskVal and (1 shl bitIdx)) != 0:
              let localIdx = baseLocal + bitIdx
              if localIdx < batchLen and batchDegrees[localIdx] > 0:
                let limitDeg = batchDegrees[localIdx]
                for powerIdx in 0 ..< limitDeg:
                  tailSums[localIdx][powerIdx] += tailBuckets[groupIdx][maskVal][powerIdx]
        if prefixBuckets[groupIdx][maskVal][0] != 0'u64:
          for bitIdx in 0 ..< 8:
            if (maskVal and (1 shl bitIdx)) != 0:
              let localIdx = baseLocal + bitIdx
              if localIdx < batchLen and batchDegrees[localIdx] > 0:
                let limitDeg = batchDegrees[localIdx]
                for powerIdx in 0 ..< limitDeg:
                  prefixSums[localIdx][powerIdx] += prefixBuckets[groupIdx][maskVal][powerIdx]
        if suffixBuckets[groupIdx][maskVal][0] != 0'u64:
          for bitIdx in 0 ..< 8:
            if (maskVal and (1 shl bitIdx)) != 0:
              let localIdx = baseLocal + bitIdx
              if localIdx < batchLen and batchDegrees[localIdx] > 0:
                let limitDeg = batchDegrees[localIdx]
                for powerIdx in 0 ..< limitDeg:
                  suffixSums[localIdx][powerIdx] += suffixBuckets[groupIdx][maskVal][powerIdx]

    for localIdx in 0 ..< batchLen:
      let targetDegree = batchDegrees[localIdx]
      if targetDegree == 0:
        continue
      let caseIdx = batchStart + localIdx
      var powerSums: array[maxDegree + 1, uint64]
      let cycleMultMod = cycleMults[localIdx] mod modulus
      for powerIdx in 0 ..< targetDegree:
        let tailPart = tailSums[localIdx][powerIdx] mod modulus
        let prefixPart = prefixSums[localIdx][powerIdx] mod modulus
        let suffixPart = suffixSums[localIdx][powerIdx] mod modulus
        var cyclePart = prefixPart + suffixPart
        if cyclePart >= modulus:
          cyclePart -= modulus
        powerSums[powerIdx + 1] = (tailPart + prefixPart + cycleMultMod * cyclePart) mod modulus
      answers[caseIdx] = computeElementary(powerSums, targetDegree, inverseTable)

    previousMaxMod = batchMaxMod
    batchStart += batchLen

  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIdx in 0 ..< caseCount:
    outputBuffer.add($answers[caseIdx])
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
