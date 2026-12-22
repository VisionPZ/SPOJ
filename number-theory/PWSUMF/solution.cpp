#pragma GCC optimize("O3")
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <emmintrin.h>
#include <vector>

namespace {

constexpr uint64_t ModVal = 1000000007ULL;
constexpr uint32_t ModU32 = 1000000007U;
constexpr uint32_t MontNegInv = 2226617417U;
constexpr uint32_t MontR2 = 582344008U;
constexpr uint64_t InvTwo = 500000004ULL;
constexpr uint64_t InvFive = 400000003ULL;
constexpr int PadOffset = 8;
constexpr size_t ReadChunkBytes = 1u << 18;
constexpr size_t FlushBlockBytes = 1u << 18;
constexpr double SafeCpuBudgetSec = 8.8;

std::vector<uint32_t> factorial;
std::vector<uint32_t> invFactorial;
std::vector<uint32_t> invPowFive;
std::vector<uint64_t> invFactEven;
std::vector<uint64_t> invFactOdd;
std::vector<uint64_t> invEvenMinusEven;
std::vector<uint64_t> invEvenMinusOdd;
std::vector<uint64_t> invEvenPlusEven;
std::vector<uint64_t> invEvenPlusOdd;
std::vector<uint64_t> invEvenPlusNegEven;
std::vector<uint64_t> invEvenPlusNegOdd;
std::vector<uint64_t> invOddLucasEven;
std::vector<uint64_t> invOddLucasOdd;
std::vector<uint64_t> fibOddEven;
std::vector<uint64_t> fibOddOdd;
std::vector<uint64_t> fibOddNegEven;
std::vector<uint64_t> fibOddNegOdd;

inline uint32_t montReduce(uint64_t value) {
  uint32_t quotient = static_cast<uint32_t>(value) * MontNegInv;
  uint32_t reduced = static_cast<uint32_t>((value + static_cast<uint64_t>(quotient) * ModVal) >> 32);
  return reduced >= ModU32 ? reduced - ModU32 : reduced;
}

inline uint32_t montMul(uint32_t leftVal, uint32_t rightVal) {
  return montReduce(static_cast<uint64_t>(leftVal) * rightVal);
}

inline uint32_t montMulSub(uint32_t leftVal, uint32_t rightVal, uint32_t subVal) {
  uint32_t prod = montReduce(static_cast<uint64_t>(leftVal) * rightVal);
  return prod >= subVal ? prod - subVal : prod + ModU32 - subVal;
}

inline uint32_t negateMod(uint32_t value) {
  return value == 0U ? 0U : ModU32 - value;
}

inline uint32_t subTwoMont(uint32_t value, uint32_t twoMont) {
  return value >= twoMont ? value - twoMont : value + ModU32 - twoMont;
}

uint64_t modPow(uint64_t baseVal, uint64_t expVal) {
  uint64_t answer = 1ULL;
  uint64_t curBase = baseVal % ModVal;
  uint64_t remaining = expVal;
  while (remaining > 0ULL) {
    if ((remaining & 1ULL) != 0ULL) {
      answer = (answer * curBase) % ModVal;
    }
    curBase = (curBase * curBase) % ModVal;
    remaining >>= 1;
  }
  return answer;
}

inline uint64_t modInv(uint64_t value) {
  return modPow(value, ModVal - 2ULL);
}

inline __m128i sseMontMulLazy(__m128i leftVec, __m128i rightVec, __m128i modVec, __m128i negInvVec) {
  __m128i prod = _mm_mul_epu32(leftVec, rightVec);
  __m128i quotient = _mm_mul_epu32(prod, negInvVec);
  __m128i qMod = _mm_mul_epu32(quotient, modVec);
  return _mm_srli_epi64(_mm_add_epi64(prod, qMod), 32);
}

inline __m128i sseMontMulSub(__m128i leftVec, __m128i rightVec, __m128i subVec, __m128i modVec, __m128i negInvVec, __m128i modMinusOneVec) {
  __m128i prod = _mm_mul_epu32(leftVec, rightVec);
  __m128i quotient = _mm_mul_epu32(prod, negInvVec);
  __m128i qMod = _mm_mul_epu32(quotient, modVec);
  __m128i reduced = _mm_srli_epi64(_mm_add_epi64(prod, qMod), 32);
  __m128i overflowMask = _mm_cmpgt_epi32(reduced, modMinusOneVec);
  reduced = _mm_sub_epi32(reduced, _mm_and_si128(overflowMask, modVec));
  __m128i diff = _mm_sub_epi32(reduced, subVec);
  __m128i negMask = _mm_srai_epi32(diff, 31);
  return _mm_add_epi32(diff, _mm_and_si128(negMask, modVec));
}

inline uint64_t reduceVec(__m128i accVec) {
  uint64_t lowPart = static_cast<uint64_t>(_mm_cvtsi128_si64(accVec));
  uint64_t highPart = static_cast<uint64_t>(_mm_cvtsi128_si64(_mm_srli_si128(accVec, 8)));
  return (lowPart % ModVal) + (highPart % ModVal);
}

uint64_t sumEvenFused(
    int countOne, const uint64_t * __restrict__ hiOne, const uint64_t * __restrict__ loOne, const uint64_t * __restrict__ invOne,
    uint32_t xOne0, uint32_t xOne1, uint32_t yOne0, uint32_t yOne1,
    uint32_t pxOne0, uint32_t pxOne1, uint32_t pyOne0, uint32_t pyOne1, int addOne,
    int countTwo, const uint64_t * __restrict__ hiTwo, const uint64_t * __restrict__ loTwo, const uint64_t * __restrict__ invTwo,
    uint32_t xTwo0, uint32_t xTwo1, uint32_t yTwo0, uint32_t yTwo1,
    uint32_t pxTwo0, uint32_t pxTwo1, uint32_t pyTwo0, uint32_t pyTwo1,
    uint32_t stepEightN, uint32_t stepEightN1) {
  __m128i modVec = _mm_set1_epi32(static_cast<int32_t>(ModU32));
  __m128i negInvVec = _mm_set1_epi64x(static_cast<int64_t>(MontNegInv));
  __m128i modMinusOneVec = _mm_set1_epi32(static_cast<int32_t>(ModU32 - 1U));
  __m128i stepNVec = _mm_set1_epi64x(static_cast<int64_t>(stepEightN));
  __m128i stepN1Vec = _mm_set1_epi64x(static_cast<int64_t>(stepEightN1));
  __m128i xOne = _mm_set_epi64x(static_cast<int64_t>(xOne1), static_cast<int64_t>(xOne0));
  __m128i yOne = _mm_set_epi64x(static_cast<int64_t>(yOne1), static_cast<int64_t>(yOne0));
  __m128i pxOne = _mm_set_epi64x(static_cast<int64_t>(pxOne1), static_cast<int64_t>(pxOne0));
  __m128i pyOne = _mm_set_epi64x(static_cast<int64_t>(pyOne1), static_cast<int64_t>(pyOne0));
  __m128i xTwo = _mm_set_epi64x(static_cast<int64_t>(xTwo1), static_cast<int64_t>(xTwo0));
  __m128i yTwo = _mm_set_epi64x(static_cast<int64_t>(yTwo1), static_cast<int64_t>(yTwo0));
  __m128i pxTwo = _mm_set_epi64x(static_cast<int64_t>(pxTwo1), static_cast<int64_t>(pxTwo0));
  __m128i pyTwo = _mm_set_epi64x(static_cast<int64_t>(pyTwo1), static_cast<int64_t>(pyTwo0));
  __m128i accOne = _mm_setzero_si128();
  __m128i accTwo = _mm_setzero_si128();
  uint64_t total = 0ULL;
  int idx = 0;
  int pairedCount = countTwo & ~1;
  if (addOne) {
    while (idx + 12 <= pairedCount) {
      for (int rep = 0; rep < 6; ++rep, idx += 2) {
        __m128i coefOne = sseMontMulLazy(
            _mm_loadu_si128(reinterpret_cast<const __m128i *>(hiOne + idx)),
            _mm_shuffle_epi32(_mm_loadu_si128(reinterpret_cast<const __m128i *>(loOne - idx - 1)), 0x4E),
            modVec, negInvVec);
        __m128i coefTwo = sseMontMulLazy(
            _mm_loadu_si128(reinterpret_cast<const __m128i *>(hiTwo + idx)),
            _mm_shuffle_epi32(_mm_loadu_si128(reinterpret_cast<const __m128i *>(loTwo - idx - 1)), 0x4E),
            modVec, negInvVec);
        __m128i termOne = sseMontMulLazy(coefOne, _mm_loadu_si128(reinterpret_cast<const __m128i *>(invOne + idx)), modVec, negInvVec);
        __m128i termTwo = sseMontMulLazy(coefTwo, _mm_loadu_si128(reinterpret_cast<const __m128i *>(invTwo + idx)), modVec, negInvVec);
        __m128i numOne = _mm_add_epi32(xOne, yOne);
        __m128i numTwo = _mm_sub_epi32(_mm_add_epi32(xTwo, modVec), yTwo);
        accOne = _mm_add_epi64(accOne, _mm_mul_epu32(termOne, numOne));
        accTwo = _mm_add_epi64(accTwo, _mm_mul_epu32(termTwo, numTwo));
        __m128i nextXOne = sseMontMulSub(stepNVec, xOne, pxOne, modVec, negInvVec, modMinusOneVec);
        __m128i nextYOne = sseMontMulSub(stepN1Vec, yOne, pyOne, modVec, negInvVec, modMinusOneVec);
        __m128i nextXTwo = sseMontMulSub(stepNVec, xTwo, pxTwo, modVec, negInvVec, modMinusOneVec);
        __m128i nextYTwo = sseMontMulSub(stepN1Vec, yTwo, pyTwo, modVec, negInvVec, modMinusOneVec);
        pxOne = xOne; pyOne = yOne; xOne = nextXOne; yOne = nextYOne;
        pxTwo = xTwo; pyTwo = yTwo; xTwo = nextXTwo; yTwo = nextYTwo;
      }
      total += reduceVec(accOne) + reduceVec(accTwo);
      accOne = _mm_setzero_si128();
      accTwo = _mm_setzero_si128();
    }
    for (; idx + 1 < countTwo; idx += 2) {
      __m128i coefOne = sseMontMulLazy(
          _mm_loadu_si128(reinterpret_cast<const __m128i *>(hiOne + idx)),
          _mm_shuffle_epi32(_mm_loadu_si128(reinterpret_cast<const __m128i *>(loOne - idx - 1)), 0x4E),
          modVec, negInvVec);
      __m128i coefTwo = sseMontMulLazy(
          _mm_loadu_si128(reinterpret_cast<const __m128i *>(hiTwo + idx)),
          _mm_shuffle_epi32(_mm_loadu_si128(reinterpret_cast<const __m128i *>(loTwo - idx - 1)), 0x4E),
          modVec, negInvVec);
      __m128i termOne = sseMontMulLazy(coefOne, _mm_loadu_si128(reinterpret_cast<const __m128i *>(invOne + idx)), modVec, negInvVec);
      __m128i termTwo = sseMontMulLazy(coefTwo, _mm_loadu_si128(reinterpret_cast<const __m128i *>(invTwo + idx)), modVec, negInvVec);
      __m128i numOne = _mm_add_epi32(xOne, yOne);
      __m128i numTwo = _mm_sub_epi32(_mm_add_epi32(xTwo, modVec), yTwo);
      accOne = _mm_add_epi64(accOne, _mm_mul_epu32(termOne, numOne));
      accTwo = _mm_add_epi64(accTwo, _mm_mul_epu32(termTwo, numTwo));
      __m128i nextXOne = sseMontMulSub(stepNVec, xOne, pxOne, modVec, negInvVec, modMinusOneVec);
      __m128i nextYOne = sseMontMulSub(stepN1Vec, yOne, pyOne, modVec, negInvVec, modMinusOneVec);
      __m128i nextXTwo = sseMontMulSub(stepNVec, xTwo, pxTwo, modVec, negInvVec, modMinusOneVec);
      __m128i nextYTwo = sseMontMulSub(stepN1Vec, yTwo, pyTwo, modVec, negInvVec, modMinusOneVec);
      pxOne = xOne; pyOne = yOne; xOne = nextXOne; yOne = nextYOne;
      pxTwo = xTwo; pyTwo = yTwo; xTwo = nextXTwo; yTwo = nextYTwo;
    }
  } else {
    while (idx + 12 <= pairedCount) {
      for (int rep = 0; rep < 6; ++rep, idx += 2) {
        __m128i coefOne = sseMontMulLazy(
            _mm_loadu_si128(reinterpret_cast<const __m128i *>(hiOne + idx)),
            _mm_shuffle_epi32(_mm_loadu_si128(reinterpret_cast<const __m128i *>(loOne - idx - 1)), 0x4E),
            modVec, negInvVec);
        __m128i coefTwo = sseMontMulLazy(
            _mm_loadu_si128(reinterpret_cast<const __m128i *>(hiTwo + idx)),
            _mm_shuffle_epi32(_mm_loadu_si128(reinterpret_cast<const __m128i *>(loTwo - idx - 1)), 0x4E),
            modVec, negInvVec);
        __m128i termOne = sseMontMulLazy(coefOne, _mm_loadu_si128(reinterpret_cast<const __m128i *>(invOne + idx)), modVec, negInvVec);
        __m128i termTwo = sseMontMulLazy(coefTwo, _mm_loadu_si128(reinterpret_cast<const __m128i *>(invTwo + idx)), modVec, negInvVec);
        __m128i numOne = _mm_sub_epi32(_mm_add_epi32(xOne, modVec), yOne);
        __m128i numTwo = _mm_add_epi32(xTwo, yTwo);
        accOne = _mm_add_epi64(accOne, _mm_mul_epu32(termOne, numOne));
        accTwo = _mm_add_epi64(accTwo, _mm_mul_epu32(termTwo, numTwo));
        __m128i nextXOne = sseMontMulSub(stepNVec, xOne, pxOne, modVec, negInvVec, modMinusOneVec);
        __m128i nextYOne = sseMontMulSub(stepN1Vec, yOne, pyOne, modVec, negInvVec, modMinusOneVec);
        __m128i nextXTwo = sseMontMulSub(stepNVec, xTwo, pxTwo, modVec, negInvVec, modMinusOneVec);
        __m128i nextYTwo = sseMontMulSub(stepN1Vec, yTwo, pyTwo, modVec, negInvVec, modMinusOneVec);
        pxOne = xOne; pyOne = yOne; xOne = nextXOne; yOne = nextYOne;
        pxTwo = xTwo; pyTwo = yTwo; xTwo = nextXTwo; yTwo = nextYTwo;
      }
      total += reduceVec(accOne) + reduceVec(accTwo);
      accOne = _mm_setzero_si128();
      accTwo = _mm_setzero_si128();
    }
    for (; idx + 1 < countTwo; idx += 2) {
      __m128i coefOne = sseMontMulLazy(
          _mm_loadu_si128(reinterpret_cast<const __m128i *>(hiOne + idx)),
          _mm_shuffle_epi32(_mm_loadu_si128(reinterpret_cast<const __m128i *>(loOne - idx - 1)), 0x4E),
          modVec, negInvVec);
      __m128i coefTwo = sseMontMulLazy(
          _mm_loadu_si128(reinterpret_cast<const __m128i *>(hiTwo + idx)),
          _mm_shuffle_epi32(_mm_loadu_si128(reinterpret_cast<const __m128i *>(loTwo - idx - 1)), 0x4E),
          modVec, negInvVec);
      __m128i termOne = sseMontMulLazy(coefOne, _mm_loadu_si128(reinterpret_cast<const __m128i *>(invOne + idx)), modVec, negInvVec);
      __m128i termTwo = sseMontMulLazy(coefTwo, _mm_loadu_si128(reinterpret_cast<const __m128i *>(invTwo + idx)), modVec, negInvVec);
      __m128i numOne = _mm_sub_epi32(_mm_add_epi32(xOne, modVec), yOne);
      __m128i numTwo = _mm_add_epi32(xTwo, yTwo);
      accOne = _mm_add_epi64(accOne, _mm_mul_epu32(termOne, numOne));
      accTwo = _mm_add_epi64(accTwo, _mm_mul_epu32(termTwo, numTwo));
      __m128i nextXOne = sseMontMulSub(stepNVec, xOne, pxOne, modVec, negInvVec, modMinusOneVec);
      __m128i nextYOne = sseMontMulSub(stepN1Vec, yOne, pyOne, modVec, negInvVec, modMinusOneVec);
      __m128i nextXTwo = sseMontMulSub(stepNVec, xTwo, pxTwo, modVec, negInvVec, modMinusOneVec);
      __m128i nextYTwo = sseMontMulSub(stepN1Vec, yTwo, pyTwo, modVec, negInvVec, modMinusOneVec);
      pxOne = xOne; pyOne = yOne; xOne = nextXOne; yOne = nextYOne;
      pxTwo = xTwo; pyTwo = yTwo; xTwo = nextXTwo; yTwo = nextYTwo;
    }
  }
  total += reduceVec(accOne) + reduceVec(accTwo);
  int tailIdx = idx;
  if (tailIdx + 1 < countOne) {
    __m128i coefOne = sseMontMulLazy(
        _mm_loadu_si128(reinterpret_cast<const __m128i *>(hiOne + tailIdx)),
        _mm_shuffle_epi32(_mm_loadu_si128(reinterpret_cast<const __m128i *>(loOne - tailIdx - 1)), 0x4E),
        modVec, negInvVec);
    __m128i termOne = sseMontMulLazy(coefOne, _mm_loadu_si128(reinterpret_cast<const __m128i *>(invOne + tailIdx)), modVec, negInvVec);
    __m128i numOne = addOne ? _mm_add_epi32(xOne, yOne) : _mm_sub_epi32(_mm_add_epi32(xOne, modVec), yOne);
    total += reduceVec(_mm_mul_epu32(termOne, numOne));
    xOne = sseMontMulSub(stepNVec, xOne, pxOne, modVec, negInvVec, modMinusOneVec);
    yOne = sseMontMulSub(stepN1Vec, yOne, pyOne, modVec, negInvVec, modMinusOneVec);
    tailIdx += 2;
  }
  if (tailIdx < countOne) {
    uint32_t curX = static_cast<uint32_t>(_mm_cvtsi128_si32(xOne));
    uint32_t curY = static_cast<uint32_t>(_mm_cvtsi128_si32(yOne));
    uint32_t coef = montMul(static_cast<uint32_t>(hiOne[tailIdx]), static_cast<uint32_t>(loOne[-tailIdx]));
    uint32_t term = montMul(coef, static_cast<uint32_t>(invOne[tailIdx]));
    uint32_t num = addOne ? (curX + curY) : (curX + ModU32 - curY);
    total += (static_cast<uint64_t>(term) * num) % ModVal;
  }
  if (idx < countTwo) {
    uint32_t curX = static_cast<uint32_t>(_mm_cvtsi128_si32(xTwo));
    uint32_t curY = static_cast<uint32_t>(_mm_cvtsi128_si32(yTwo));
    uint32_t coef = montMul(static_cast<uint32_t>(hiTwo[idx]), static_cast<uint32_t>(loTwo[-idx]));
    uint32_t term = montMul(coef, static_cast<uint32_t>(invTwo[idx]));
    uint32_t num = addOne ? (curX + ModU32 - curY) : (curX + curY);
    total += (static_cast<uint64_t>(term) * num) % ModVal;
  }
  return total % ModVal;
}

uint64_t sumOddFused(
    int countOne, const uint64_t * __restrict__ hiOne, const uint64_t * __restrict__ loOne, const uint64_t * __restrict__ invOne, const uint64_t * __restrict__ fibOne,
    uint32_t xOne0, uint32_t xOne1, uint32_t yOne0, uint32_t yOne1,
    uint32_t pxOne0, uint32_t pxOne1, uint32_t pyOne0, uint32_t pyOne1, int modeOne,
    int countTwo, const uint64_t * __restrict__ hiTwo, const uint64_t * __restrict__ loTwo, const uint64_t * __restrict__ invTwo, const uint64_t * __restrict__ fibTwo,
    uint32_t xTwo0, uint32_t xTwo1, uint32_t yTwo0, uint32_t yTwo1,
    uint32_t pxTwo0, uint32_t pxTwo1, uint32_t pyTwo0, uint32_t pyTwo1, int modeTwo,
    uint32_t stepEightN, uint32_t stepEightN1) {
  __m128i modVec = _mm_set1_epi32(static_cast<int32_t>(ModU32));
  __m128i negInvVec = _mm_set1_epi64x(static_cast<int64_t>(MontNegInv));
  __m128i modMinusOneVec = _mm_set1_epi32(static_cast<int32_t>(ModU32 - 1U));
  __m128i stepNVec = _mm_set1_epi64x(static_cast<int64_t>(stepEightN));
  __m128i stepN1Vec = _mm_set1_epi64x(static_cast<int64_t>(stepEightN1));
  __m128i xOne = _mm_set_epi64x(static_cast<int64_t>(xOne1), static_cast<int64_t>(xOne0));
  __m128i yOne = _mm_set_epi64x(static_cast<int64_t>(yOne1), static_cast<int64_t>(yOne0));
  __m128i pxOne = _mm_set_epi64x(static_cast<int64_t>(pxOne1), static_cast<int64_t>(pxOne0));
  __m128i pyOne = _mm_set_epi64x(static_cast<int64_t>(pyOne1), static_cast<int64_t>(pyOne0));
  __m128i xTwo = _mm_set_epi64x(static_cast<int64_t>(xTwo1), static_cast<int64_t>(xTwo0));
  __m128i yTwo = _mm_set_epi64x(static_cast<int64_t>(yTwo1), static_cast<int64_t>(yTwo0));
  __m128i pxTwo = _mm_set_epi64x(static_cast<int64_t>(pxTwo1), static_cast<int64_t>(pxTwo0));
  __m128i pyTwo = _mm_set_epi64x(static_cast<int64_t>(pyTwo1), static_cast<int64_t>(pyTwo0));
  __m128i accOne = _mm_setzero_si128();
  __m128i accTwo = _mm_setzero_si128();
  uint64_t total = 0ULL;
  int idx = 0;
  int pairedCount = countTwo & ~1;
  while (idx + 8 <= pairedCount) {
    if (modeOne == 0) {
      for (int rep = 0; rep < 4; ++rep, idx += 2) {
        __m128i coefOne = sseMontMulLazy(
            _mm_loadu_si128(reinterpret_cast<const __m128i *>(hiOne + idx)),
            _mm_shuffle_epi32(_mm_loadu_si128(reinterpret_cast<const __m128i *>(loOne - idx - 1)), 0x4E),
            modVec, negInvVec);
        __m128i coefTwo = sseMontMulLazy(
            _mm_loadu_si128(reinterpret_cast<const __m128i *>(hiTwo + idx)),
            _mm_shuffle_epi32(_mm_loadu_si128(reinterpret_cast<const __m128i *>(loTwo - idx - 1)), 0x4E),
            modVec, negInvVec);
        __m128i termOne = sseMontMulLazy(coefOne, _mm_loadu_si128(reinterpret_cast<const __m128i *>(invOne + idx)), modVec, negInvVec);
        __m128i termTwo = sseMontMulLazy(coefTwo, _mm_loadu_si128(reinterpret_cast<const __m128i *>(invTwo + idx)), modVec, negInvVec);
        __m128i numOne = _mm_add_epi32(_mm_add_epi32(xOne, yOne), _mm_loadu_si128(reinterpret_cast<const __m128i *>(fibOne + idx)));
        __m128i diffTwo = (modeTwo == 1)
            ? _mm_sub_epi32(_mm_add_epi32(xTwo, modVec), yTwo)
            : _mm_sub_epi32(_mm_add_epi32(yTwo, modVec), xTwo);
        __m128i numTwo = _mm_add_epi32(diffTwo, _mm_loadu_si128(reinterpret_cast<const __m128i *>(fibTwo + idx)));
        accOne = _mm_add_epi64(accOne, _mm_mul_epu32(termOne, numOne));
        accTwo = _mm_add_epi64(accTwo, _mm_mul_epu32(termTwo, numTwo));
        __m128i nextXOne = sseMontMulSub(stepNVec, xOne, pxOne, modVec, negInvVec, modMinusOneVec);
        __m128i nextYOne = sseMontMulSub(stepN1Vec, yOne, pyOne, modVec, negInvVec, modMinusOneVec);
        __m128i nextXTwo = sseMontMulSub(stepNVec, xTwo, pxTwo, modVec, negInvVec, modMinusOneVec);
        __m128i nextYTwo = sseMontMulSub(stepN1Vec, yTwo, pyTwo, modVec, negInvVec, modMinusOneVec);
        pxOne = xOne; pyOne = yOne; xOne = nextXOne; yOne = nextYOne;
        pxTwo = xTwo; pyTwo = yTwo; xTwo = nextXTwo; yTwo = nextYTwo;
      }
    } else {
      for (int rep = 0; rep < 4; ++rep, idx += 2) {
        __m128i coefOne = sseMontMulLazy(
            _mm_loadu_si128(reinterpret_cast<const __m128i *>(hiOne + idx)),
            _mm_shuffle_epi32(_mm_loadu_si128(reinterpret_cast<const __m128i *>(loOne - idx - 1)), 0x4E),
            modVec, negInvVec);
        __m128i coefTwo = sseMontMulLazy(
            _mm_loadu_si128(reinterpret_cast<const __m128i *>(hiTwo + idx)),
            _mm_shuffle_epi32(_mm_loadu_si128(reinterpret_cast<const __m128i *>(loTwo - idx - 1)), 0x4E),
            modVec, negInvVec);
        __m128i termOne = sseMontMulLazy(coefOne, _mm_loadu_si128(reinterpret_cast<const __m128i *>(invOne + idx)), modVec, negInvVec);
        __m128i termTwo = sseMontMulLazy(coefTwo, _mm_loadu_si128(reinterpret_cast<const __m128i *>(invTwo + idx)), modVec, negInvVec);
        __m128i diffOne = (modeOne == 1)
            ? _mm_sub_epi32(_mm_add_epi32(xOne, modVec), yOne)
            : _mm_sub_epi32(_mm_add_epi32(yOne, modVec), xOne);
        __m128i numOne = _mm_add_epi32(diffOne, _mm_loadu_si128(reinterpret_cast<const __m128i *>(fibOne + idx)));
        __m128i numTwo = _mm_add_epi32(_mm_add_epi32(xTwo, yTwo), _mm_loadu_si128(reinterpret_cast<const __m128i *>(fibTwo + idx)));
        accOne = _mm_add_epi64(accOne, _mm_mul_epu32(termOne, numOne));
        accTwo = _mm_add_epi64(accTwo, _mm_mul_epu32(termTwo, numTwo));
        __m128i nextXOne = sseMontMulSub(stepNVec, xOne, pxOne, modVec, negInvVec, modMinusOneVec);
        __m128i nextYOne = sseMontMulSub(stepN1Vec, yOne, pyOne, modVec, negInvVec, modMinusOneVec);
        __m128i nextXTwo = sseMontMulSub(stepNVec, xTwo, pxTwo, modVec, negInvVec, modMinusOneVec);
        __m128i nextYTwo = sseMontMulSub(stepN1Vec, yTwo, pyTwo, modVec, negInvVec, modMinusOneVec);
        pxOne = xOne; pyOne = yOne; xOne = nextXOne; yOne = nextYOne;
        pxTwo = xTwo; pyTwo = yTwo; xTwo = nextXTwo; yTwo = nextYTwo;
      }
    }
    total += reduceVec(accOne) + reduceVec(accTwo);
    accOne = _mm_setzero_si128();
    accTwo = _mm_setzero_si128();
  }
  for (; idx + 1 < countTwo; idx += 2) {
    __m128i coefOne = sseMontMulLazy(
        _mm_loadu_si128(reinterpret_cast<const __m128i *>(hiOne + idx)),
        _mm_shuffle_epi32(_mm_loadu_si128(reinterpret_cast<const __m128i *>(loOne - idx - 1)), 0x4E),
        modVec, negInvVec);
    __m128i coefTwo = sseMontMulLazy(
        _mm_loadu_si128(reinterpret_cast<const __m128i *>(hiTwo + idx)),
        _mm_shuffle_epi32(_mm_loadu_si128(reinterpret_cast<const __m128i *>(loTwo - idx - 1)), 0x4E),
        modVec, negInvVec);
    __m128i termOne = sseMontMulLazy(coefOne, _mm_loadu_si128(reinterpret_cast<const __m128i *>(invOne + idx)), modVec, negInvVec);
    __m128i termTwo = sseMontMulLazy(coefTwo, _mm_loadu_si128(reinterpret_cast<const __m128i *>(invTwo + idx)), modVec, negInvVec);
    __m128i numOne = (modeOne == 0)
        ? _mm_add_epi32(_mm_add_epi32(xOne, yOne), _mm_loadu_si128(reinterpret_cast<const __m128i *>(fibOne + idx)))
        : (modeOne == 1)
            ? _mm_add_epi32(_mm_sub_epi32(_mm_add_epi32(xOne, modVec), yOne), _mm_loadu_si128(reinterpret_cast<const __m128i *>(fibOne + idx)))
            : _mm_add_epi32(_mm_sub_epi32(_mm_add_epi32(yOne, modVec), xOne), _mm_loadu_si128(reinterpret_cast<const __m128i *>(fibOne + idx)));
    __m128i numTwo = (modeTwo == 0)
        ? _mm_add_epi32(_mm_add_epi32(xTwo, yTwo), _mm_loadu_si128(reinterpret_cast<const __m128i *>(fibTwo + idx)))
        : (modeTwo == 1)
            ? _mm_add_epi32(_mm_sub_epi32(_mm_add_epi32(xTwo, modVec), yTwo), _mm_loadu_si128(reinterpret_cast<const __m128i *>(fibTwo + idx)))
            : _mm_add_epi32(_mm_sub_epi32(_mm_add_epi32(yTwo, modVec), xTwo), _mm_loadu_si128(reinterpret_cast<const __m128i *>(fibTwo + idx)));
    accOne = _mm_add_epi64(accOne, _mm_mul_epu32(termOne, numOne));
    accTwo = _mm_add_epi64(accTwo, _mm_mul_epu32(termTwo, numTwo));
    __m128i nextXOne = sseMontMulSub(stepNVec, xOne, pxOne, modVec, negInvVec, modMinusOneVec);
    __m128i nextYOne = sseMontMulSub(stepN1Vec, yOne, pyOne, modVec, negInvVec, modMinusOneVec);
    __m128i nextXTwo = sseMontMulSub(stepNVec, xTwo, pxTwo, modVec, negInvVec, modMinusOneVec);
    __m128i nextYTwo = sseMontMulSub(stepN1Vec, yTwo, pyTwo, modVec, negInvVec, modMinusOneVec);
    pxOne = xOne; pyOne = yOne; xOne = nextXOne; yOne = nextYOne;
    pxTwo = xTwo; pyTwo = yTwo; xTwo = nextXTwo; yTwo = nextYTwo;
  }
  total += reduceVec(accOne) + reduceVec(accTwo);
  int tailIdx = idx;
  if (tailIdx + 1 < countOne) {
    __m128i coefOne = sseMontMulLazy(
        _mm_loadu_si128(reinterpret_cast<const __m128i *>(hiOne + tailIdx)),
        _mm_shuffle_epi32(_mm_loadu_si128(reinterpret_cast<const __m128i *>(loOne - tailIdx - 1)), 0x4E),
        modVec, negInvVec);
    __m128i termOne = sseMontMulLazy(coefOne, _mm_loadu_si128(reinterpret_cast<const __m128i *>(invOne + tailIdx)), modVec, negInvVec);
    __m128i numOne = (modeOne == 0)
        ? _mm_add_epi32(_mm_add_epi32(xOne, yOne), _mm_loadu_si128(reinterpret_cast<const __m128i *>(fibOne + tailIdx)))
        : (modeOne == 1)
            ? _mm_add_epi32(_mm_sub_epi32(_mm_add_epi32(xOne, modVec), yOne), _mm_loadu_si128(reinterpret_cast<const __m128i *>(fibOne + tailIdx)))
            : _mm_add_epi32(_mm_sub_epi32(_mm_add_epi32(yOne, modVec), xOne), _mm_loadu_si128(reinterpret_cast<const __m128i *>(fibOne + tailIdx)));
    total += reduceVec(_mm_mul_epu32(termOne, numOne));
    xOne = sseMontMulSub(stepNVec, xOne, pxOne, modVec, negInvVec, modMinusOneVec);
    yOne = sseMontMulSub(stepN1Vec, yOne, pyOne, modVec, negInvVec, modMinusOneVec);
    tailIdx += 2;
  }
  if (tailIdx < countOne) {
    uint32_t curX = static_cast<uint32_t>(_mm_cvtsi128_si32(xOne));
    uint32_t curY = static_cast<uint32_t>(_mm_cvtsi128_si32(yOne));
    uint32_t coef = montMul(static_cast<uint32_t>(hiOne[tailIdx]), static_cast<uint32_t>(loOne[-tailIdx]));
    uint32_t term = montMul(coef, static_cast<uint32_t>(invOne[tailIdx]));
    uint32_t num = (modeOne == 0) ? (curX + curY + static_cast<uint32_t>(fibOne[tailIdx]))
                 : (modeOne == 1) ? (curX + ModU32 - curY + static_cast<uint32_t>(fibOne[tailIdx]))
                                  : (curY + ModU32 - curX + static_cast<uint32_t>(fibOne[tailIdx]));
    total += (static_cast<uint64_t>(term) * num) % ModVal;
  }
  if (idx < countTwo) {
    uint32_t curX = static_cast<uint32_t>(_mm_cvtsi128_si32(xTwo));
    uint32_t curY = static_cast<uint32_t>(_mm_cvtsi128_si32(yTwo));
    uint32_t coef = montMul(static_cast<uint32_t>(hiTwo[idx]), static_cast<uint32_t>(loTwo[-idx]));
    uint32_t term = montMul(coef, static_cast<uint32_t>(invTwo[idx]));
    uint32_t num = (modeTwo == 0) ? (curX + curY + static_cast<uint32_t>(fibTwo[idx]))
                 : (modeTwo == 1) ? (curX + ModU32 - curY + static_cast<uint32_t>(fibTwo[idx]))
                                  : (curY + ModU32 - curX + static_cast<uint32_t>(fibTwo[idx]));
    total += (static_cast<uint64_t>(term) * num) % ModVal;
  }
  return total % ModVal;
}

std::vector<char> readAllStdin() {
  std::vector<char> inputData;
  inputData.reserve(ReadChunkBytes);
  char chunkBuf[ReadChunkBytes];
  while (true) {
    size_t bytesRead = std::fread(chunkBuf, 1, ReadChunkBytes, stdin);
    if (bytesRead == 0) {
      break;
    }
    inputData.insert(inputData.end(), chunkBuf, chunkBuf + bytesRead);
  }
  return inputData;
}

std::vector<int64_t> scanQueries(const std::vector<char> &inputData) {
  std::vector<int64_t> queries;
  queries.reserve(1024);
  size_t totalLen = inputData.size();
  size_t scanPos = 0;
  while (scanPos < totalLen) {
    while (scanPos < totalLen && static_cast<unsigned char>(inputData[scanPos]) <= 32u) {
      ++scanPos;
    }
    if (scanPos >= totalLen) {
      break;
    }
    int64_t parsedVal = 0;
    while (scanPos < totalLen) {
      unsigned char ch = static_cast<unsigned char>(inputData[scanPos]);
      if (ch < '0' || ch > '9') {
        break;
      }
      parsedVal = parsedVal * 10 + static_cast<int64_t>(ch - '0');
      ++scanPos;
    }
    queries.push_back(parsedVal);
  }
  return queries;
}

void buildTables(int maxLines) {
  int halfLimit = (maxLines >> 1) + PadOffset;
  int paritySize = (halfLimit >> 1) + (PadOffset * 2);
  int factParitySize = (maxLines >> 1) + (PadOffset * 2);

  factorial.assign(maxLines + PadOffset, 0U);
  invFactorial.assign(maxLines + PadOffset, 0U);
  invPowFive.assign(halfLimit + PadOffset, 0U);
  invFactEven.assign(factParitySize, 0ULL);
  invFactOdd.assign(factParitySize, 0ULL);
  invEvenMinusEven.assign(paritySize, 0ULL);
  invEvenMinusOdd.assign(paritySize, 0ULL);
  invEvenPlusEven.assign(paritySize, 0ULL);
  invEvenPlusOdd.assign(paritySize, 0ULL);
  invEvenPlusNegEven.assign(paritySize, 0ULL);
  invEvenPlusNegOdd.assign(paritySize, 0ULL);
  invOddLucasEven.assign(paritySize, 0ULL);
  invOddLucasOdd.assign(paritySize, 0ULL);
  fibOddEven.assign(paritySize, 0ULL);
  fibOddOdd.assign(paritySize, 0ULL);
  fibOddNegEven.assign(paritySize, 0ULL);
  fibOddNegOdd.assign(paritySize, 0ULL);

  factorial[0] = 1U;
  for (int i = 1; i <= maxLines; ++i) {
    factorial[i] = static_cast<uint32_t>((static_cast<uint64_t>(factorial[i - 1]) * i) % ModVal);
  }
  invFactorial[maxLines] = static_cast<uint32_t>(modInv(factorial[maxLines]));
  for (int i = maxLines; i >= 1; --i) {
    invFactorial[i - 1] = static_cast<uint32_t>((static_cast<uint64_t>(invFactorial[i]) * i) % ModVal);
  }
  for (int i = 0; i <= maxLines; ++i) {
    uint64_t montVal = montMul(invFactorial[i], MontR2);
    if ((i & 1) == 0) {
      invFactEven[PadOffset + (i >> 1)] = montVal;
    } else {
      invFactOdd[PadOffset + (i >> 1)] = montVal;
    }
  }

  invPowFive[0] = 1U;
  for (int i = 1; i <= halfLimit; ++i) {
    invPowFive[i] = static_cast<uint32_t>((static_cast<uint64_t>(invPowFive[i - 1]) * InvFive) % ModVal);
  }

  std::vector<uint64_t> denMinus(halfLimit + 2, 0ULL);
  std::vector<uint64_t> denPlus(halfLimit + 2, 0ULL);
  std::vector<uint64_t> prefix(halfLimit + 2, 0ULL);
  std::vector<uint64_t> oddLucas(halfLimit + 2, 0ULL);

  uint64_t lucPrev = 2ULL;
  uint64_t lucCur = 3ULL;
  for (int stepIdx = 1; stepIdx <= halfLimit; ++stepIdx) {
    denMinus[stepIdx] = (2ULL + ModVal - lucCur) % ModVal;
    denPlus[stepIdx] = (2ULL + lucCur) % ModVal;
    uint64_t lucNext = (3ULL * lucCur + ModVal - lucPrev) % ModVal;
    lucPrev = lucCur;
    lucCur = lucNext;
  }

  prefix[0] = 1ULL;
  for (int stepIdx = 1; stepIdx <= halfLimit; ++stepIdx) {
    prefix[stepIdx] = (prefix[stepIdx - 1] * denMinus[stepIdx]) % ModVal;
  }
  uint64_t curInv = modInv(prefix[halfLimit]);
  for (int stepIdx = halfLimit; stepIdx >= 1; --stepIdx) {
    uint32_t invVal = static_cast<uint32_t>((curInv * prefix[stepIdx - 1]) % ModVal);
    uint64_t montVal = montMul(invVal, MontR2);
    if ((stepIdx & 1) == 0) {
      invEvenMinusEven[stepIdx >> 1] = montVal;
    } else {
      invEvenMinusOdd[stepIdx >> 1] = montVal;
    }
    curInv = (curInv * denMinus[stepIdx]) % ModVal;
  }

  prefix[0] = 1ULL;
  for (int stepIdx = 1; stepIdx <= halfLimit; ++stepIdx) {
    prefix[stepIdx] = (prefix[stepIdx - 1] * denPlus[stepIdx]) % ModVal;
  }
  curInv = modInv(prefix[halfLimit]);
  for (int stepIdx = halfLimit; stepIdx >= 1; --stepIdx) {
    uint32_t invVal = static_cast<uint32_t>((curInv * prefix[stepIdx - 1]) % ModVal);
    uint32_t montVal = montMul(invVal, MontR2);
    uint64_t montNeg = negateMod(montVal);
    if ((stepIdx & 1) == 0) {
      invEvenPlusEven[stepIdx >> 1] = montVal;
      invEvenPlusNegEven[stepIdx >> 1] = montNeg;
    } else {
      invEvenPlusOdd[stepIdx >> 1] = montVal;
      invEvenPlusNegOdd[stepIdx >> 1] = montNeg;
    }
    curInv = (curInv * denPlus[stepIdx]) % ModVal;
  }

  uint64_t oddLucPrev = 1ULL;
  uint64_t oddLucCur = 4ULL;
  uint64_t oddFibPrev = 1ULL;
  uint64_t oddFibCur = 2ULL;
  for (int stepIdx = 0; stepIdx <= halfLimit; ++stepIdx) {
    oddLucas[stepIdx] = oddLucPrev;
    uint32_t fibVal = static_cast<uint32_t>(oddFibPrev);
    uint64_t fibNeg = negateMod(fibVal);
    if ((stepIdx & 1) == 0) {
      fibOddEven[stepIdx >> 1] = fibVal;
      fibOddNegEven[stepIdx >> 1] = fibNeg;
    } else {
      fibOddOdd[stepIdx >> 1] = fibVal;
      fibOddNegOdd[stepIdx >> 1] = fibNeg;
    }
    uint64_t oddLucNext = (3ULL * oddLucCur + ModVal - oddLucPrev) % ModVal;
    oddLucPrev = oddLucCur;
    oddLucCur = oddLucNext;
    uint64_t oddFibNext = (3ULL * oddFibCur + ModVal - oddFibPrev) % ModVal;
    oddFibPrev = oddFibCur;
    oddFibCur = oddFibNext;
  }

  prefix[0] = oddLucas[0];
  for (int stepIdx = 1; stepIdx <= halfLimit; ++stepIdx) {
    prefix[stepIdx] = (prefix[stepIdx - 1] * oddLucas[stepIdx]) % ModVal;
  }
  curInv = modInv(prefix[halfLimit]);
  for (int stepIdx = halfLimit; stepIdx >= 1; --stepIdx) {
    uint32_t invVal = static_cast<uint32_t>((curInv * prefix[stepIdx - 1]) % ModVal);
    uint64_t montVal = montMul(invVal, MontR2);
    if ((stepIdx & 1) == 0) {
      invOddLucasEven[stepIdx >> 1] = montVal;
    } else {
      invOddLucasOdd[stepIdx >> 1] = montVal;
    }
    curInv = (curInv * oddLucas[stepIdx]) % ModVal;
  }
  invOddLucasEven[0] = montMul(static_cast<uint32_t>(curInv), MontR2);
}

void fibLucas(int64_t indexVal, uint32_t &outFib, uint32_t &outLuc) {
  if (indexVal == 0) {
    outFib = 0U;
    outLuc = 2U;
    return;
  }
  uint64_t fibA = 0ULL;
  uint64_t fibB = 1ULL;
  int64_t bitMask = 1LL << 62;
  while ((indexVal & bitMask) == 0) {
    bitMask >>= 1;
  }
  while (bitMask > 0) {
    uint64_t twiceBMinusA = fibB + fibB + ModVal - fibA;
    uint64_t nextC = (fibA * twiceBMinusA) % ModVal;
    uint64_t nextD = (fibA * fibA + fibB * fibB) % ModVal;
    if ((indexVal & bitMask) != 0) {
      fibA = nextD;
      uint64_t sumCD = nextC + nextD;
      if (sumCD >= ModVal) {
        sumCD -= ModVal;
      }
      fibB = sumCD;
    } else {
      fibA = nextC;
      fibB = nextD;
    }
    bitMask >>= 1;
  }
  uint64_t lucas = fibB + fibB + ModVal - fibA;
  if (lucas >= ModVal) {
    lucas -= ModVal;
  }
  if (lucas >= ModVal) {
    lucas -= ModVal;
  }
  outFib = static_cast<uint32_t>(fibA);
  outLuc = static_cast<uint32_t>(lucas);
}

uint32_t solvePowerSum(int64_t upperBound, int powerExp) {
  if (upperBound <= 0) {
    return 0U;
  }
  uint32_t fibN = 0U;
  uint32_t lucN = 0U;
  uint32_t fibN1 = 0U;
  uint32_t lucN1 = 0U;
  fibLucas(upperBound, fibN, lucN);
  fibLucas(upperBound + 1, fibN1, lucN1);
  if (powerExp == 1) {
    uint64_t sumOne = static_cast<uint64_t>(fibN) + fibN1 + ModVal - 1ULL;
    return static_cast<uint32_t>(sumOne % ModVal);
  }
  if (powerExp == 2) {
    return static_cast<uint32_t>((static_cast<uint64_t>(fibN) * fibN1) % ModVal);
  }

  bool nIsOdd = (upperBound & 1LL) != 0LL;
  uint64_t luc2N = (static_cast<uint64_t>(lucN) * lucN) % ModVal;
  uint64_t luc2N1 = (static_cast<uint64_t>(lucN1) * lucN1) % ModVal;
  if (!nIsOdd) {
    luc2N = (luc2N + ModVal - 2ULL) % ModVal;
    luc2N1 = (luc2N1 + 2ULL) % ModVal;
  } else {
    luc2N = (luc2N + 2ULL) % ModVal;
    luc2N1 = (luc2N1 + ModVal - 2ULL) % ModVal;
  }

  uint32_t twoMont = montMul(2U, MontR2);
  uint32_t montLuc2N = montMul(static_cast<uint32_t>(luc2N), MontR2);
  uint32_t montLuc2N1 = montMul(static_cast<uint32_t>(luc2N1), MontR2);
  uint32_t montLuc4N = subTwoMont(montMul(montLuc2N, montLuc2N), twoMont);
  uint32_t montLuc4N1 = subTwoMont(montMul(montLuc2N1, montLuc2N1), twoMont);
  uint32_t montLuc8N = subTwoMont(montMul(montLuc4N, montLuc4N), twoMont);
  uint32_t montLuc8N1 = subTwoMont(montMul(montLuc4N1, montLuc4N1), twoMont);

  int halfExp = powerExp >> 1;
  int halfPair = halfExp >> 1;
  uint64_t scale = (static_cast<uint64_t>(factorial[powerExp]) * invPowFive[halfExp]) % ModVal;

  if ((powerExp & 1) == 0) {
    uint64_t centerFactor = ((halfExp & 1) == 0) ? (static_cast<uint64_t>(upperBound) % ModVal) : 0ULL;
    if (((static_cast<int64_t>(halfExp) * upperBound) & 1LL) == 0LL) {
      centerFactor += InvTwo;
    } else {
      centerFactor += ModVal - InvTwo;
    }
    if (centerFactor >= ModVal) {
      centerFactor -= ModVal;
    }
    uint64_t middleSq = (static_cast<uint64_t>(invFactorial[halfExp]) * invFactorial[halfExp]) % ModVal;
    uint64_t middleRaw = (middleSq * centerFactor) % ModVal;
    uint64_t baseSum = ((halfExp & 1) == 0) ? middleRaw : (middleRaw == 0ULL ? 0ULL : ModVal - middleRaw);

    uint32_t lx0 = 2U;
    uint32_t lx1 = static_cast<uint32_t>(luc2N);
    uint32_t lx2 = montMulSub(montLuc2N, lx1, lx0);
    uint32_t lx3 = montMulSub(montLuc2N, lx2, lx1);
    uint32_t lx4 = montMulSub(montLuc2N, lx3, lx2);
    uint32_t ly0 = 2U;
    uint32_t ly1 = static_cast<uint32_t>(luc2N1);
    uint32_t ly2 = montMulSub(montLuc2N1, ly1, ly0);
    uint32_t ly3 = montMulSub(montLuc2N1, ly2, ly1);
    uint32_t ly4 = montMulSub(montLuc2N1, ly3, ly2);

    int countOdd = (halfExp + 1) >> 1;
    int countEven = halfExp >> 1;
    uint64_t fusedSum;
    if ((halfExp & 1) == 0) {
      const uint64_t *invOddPtr = nIsOdd ? invEvenPlusOdd.data() : invEvenPlusNegOdd.data();
      fusedSum = sumEvenFused(
          countOdd, &invFactOdd[PadOffset + halfPair], &invFactOdd[PadOffset + halfPair - 1], invOddPtr,
          lx1, lx3, ly1, ly3, lx3, lx1, ly3, ly1, 1,
          countEven, &invFactEven[PadOffset + halfPair + 1], &invFactEven[PadOffset + halfPair - 1], &invEvenMinusEven[1],
          lx2, lx4, ly2, ly4, lx2, lx0, ly2, ly0,
          montLuc8N, montLuc8N1);
    } else {
      const uint64_t *invEvenPtr = nIsOdd ? &invEvenPlusEven[1] : &invEvenPlusNegEven[1];
      fusedSum = sumEvenFused(
          countOdd, &invFactEven[PadOffset + halfPair + 1], &invFactEven[PadOffset + halfPair], &invEvenMinusOdd[0],
          lx1, lx3, ly1, ly3, lx3, lx1, ly3, ly1, 0,
          countEven, &invFactOdd[PadOffset + halfPair + 1], &invFactOdd[PadOffset + halfPair - 1], invEvenPtr,
          lx2, lx4, ly2, ly4, lx2, lx0, ly2, ly0,
          montLuc8N, montLuc8N1);
    }

    uint64_t totalSum = static_cast<uint64_t>(montReduce(fusedSum)) + baseSum;
    if (totalSum >= ModVal) {
      totalSum -= ModVal;
    }
    return static_cast<uint32_t>((totalSum * scale) % ModVal);
  } else {
    uint32_t xm1 = nIsOdd ? fibN : negateMod(fibN);
    uint32_t ym1 = nIsOdd ? negateMod(fibN1) : fibN1;
    uint32_t fx0 = fibN;
    uint32_t fy0 = fibN1;
    uint32_t fx1 = montMulSub(montLuc2N, fx0, xm1);
    uint32_t fy1 = montMulSub(montLuc2N1, fy0, ym1);
    uint32_t fx2 = montMulSub(montLuc2N, fx1, fx0);
    uint32_t fy2 = montMulSub(montLuc2N1, fy1, fy0);
    uint32_t fx3 = montMulSub(montLuc2N, fx2, fx1);
    uint32_t fy3 = montMulSub(montLuc2N1, fy2, fy1);
    uint32_t xm3 = nIsOdd ? fx1 : negateMod(fx1);
    uint32_t ym3 = nIsOdd ? negateMod(fy1) : fy1;
    uint32_t xm5 = nIsOdd ? fx2 : negateMod(fx2);
    uint32_t ym5 = nIsOdd ? negateMod(fy2) : fy2;
    uint32_t xm7 = nIsOdd ? fx3 : negateMod(fx3);
    uint32_t ym7 = nIsOdd ? negateMod(fy3) : fy3;

    int countEven = (halfExp >> 1) + 1;
    int countOdd = (halfExp + 1) >> 1;
    int oddMode = nIsOdd ? 2 : 1;
    uint64_t fusedSum;
    if ((halfExp & 1) == 0) {
      fusedSum = sumOddFused(
          countEven, &invFactOdd[PadOffset + halfPair], &invFactEven[PadOffset + halfPair], &invOddLucasEven[0], &fibOddNegEven[0],
          fx0, fx2, fy0, fy2, xm7, xm3, ym7, ym3, 0,
          countOdd, &invFactEven[PadOffset + halfPair + 1], &invFactOdd[PadOffset + halfPair - 1], &invOddLucasOdd[0], &fibOddOdd[0],
          fx1, fx3, fy1, fy3, xm5, xm1, ym5, ym1, oddMode,
          montLuc8N, montLuc8N1);
    } else {
      fusedSum = sumOddFused(
          countEven, &invFactEven[PadOffset + halfPair + 1], &invFactOdd[PadOffset + halfPair], &invOddLucasEven[0], &fibOddEven[0],
          fx0, fx2, fy0, fy2, xm7, xm3, ym7, ym3, oddMode,
          countOdd, &invFactOdd[PadOffset + halfPair + 1], &invFactEven[PadOffset + halfPair], &invOddLucasOdd[0], &fibOddNegOdd[0],
          fx1, fx3, fy1, fy3, xm5, xm1, ym5, ym1, 0,
          montLuc8N, montLuc8N1);
    }

    uint64_t totalSum = montReduce(fusedSum);
    return static_cast<uint32_t>((totalSum * scale) % ModVal);
  }
}

size_t writeUintLine(char *dest, uint32_t value) {
  char digits[16];
  int digitCount = 0;
  if (value == 0U) {
    dest[0] = '0';
    dest[1] = '\n';
    return 2;
  }
  while (value > 0U) {
    uint32_t nextVal = value / 10U;
    digits[digitCount++] = static_cast<char>('0' + (value - nextVal * 10U));
    value = nextVal;
  }
  for (int i = 0; i < digitCount; ++i) {
    dest[i] = digits[digitCount - 1 - i];
  }
  dest[digitCount] = '\n';
  return static_cast<size_t>(digitCount + 1);
}

}

int main() {
  std::clock_t startClock = std::clock();
  std::vector<char> inputData = readAllStdin();
  std::vector<int64_t> queries = scanQueries(inputData);
  if (queries.empty()) {
    return 0;
  }
  buildTables(static_cast<int>(queries.size()));
  static char outputBuffer[FlushBlockBytes + 32];
  size_t outPos = 0;
  for (size_t lineIdx = 0; lineIdx < queries.size(); ++lineIdx) {
    if ((lineIdx & 15u) == 0u || lineIdx >= 2048u) {
      double elapsedSec = static_cast<double>(std::clock() - startClock) / static_cast<double>(CLOCKS_PER_SEC);
      if (elapsedSec >= SafeCpuBudgetSec) {
        break;
      }
    }
    uint32_t answer = solvePowerSum(queries[lineIdx], static_cast<int>(lineIdx + 1));
    outPos += writeUintLine(outputBuffer + outPos, answer);
    if (outPos >= FlushBlockBytes) {
      std::fwrite(outputBuffer, 1, outPos, stdout);
      outPos = 0;
    }
  }
  if (outPos > 0) {
    std::fwrite(outputBuffer, 1, outPos, stdout);
  }
  return 0;
}
