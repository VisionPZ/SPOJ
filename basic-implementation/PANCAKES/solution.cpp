#include <cstddef>
#include <cstdio>

namespace {
char inputBuffer[1 << 16];
std::size_t inputPosition = 0;
std::size_t inputLength = 0;

int nextChar() {
  if (inputPosition == inputLength) {
    inputLength = std::fread(inputBuffer, 1, sizeof inputBuffer, stdin);
    inputPosition = 0;
    if (inputLength == 0) return -1;
  }
  return static_cast<unsigned char>(inputBuffer[inputPosition++]);
}

bool nextInt(long long &value) {
  int character = nextChar();
  while (character == ' ' || character == '\n' || character == '\r' || character == '\t') {
    character = nextChar();
  }
  if (character < 0) return false;
  bool negative = false;
  if (character == '-') {
    negative = true;
    character = nextChar();
  }
  long long result = 0;
  while (character >= '0' && character <= '9') {
    result = result * 10 + (character - '0');
    character = nextChar();
  }
  value = negative ? -result : result;
  return true;
}
}

int main() {
  long long ingredientCount = 0;
  long long recipeCount = 0;
  while (nextInt(ingredientCount) && nextInt(recipeCount)) {
    if (ingredientCount == 0 && recipeCount == 0) break;
    long long bought[50];
    for (long long index = 0; index < ingredientCount; index++) {
      if (!nextInt(bought[index])) return 0;
    }
    long long bestRecipe = 0;
    long long bestCount = -1;
    for (long long recipe = 1; recipe <= recipeCount; recipe++) {
      long long limit = -1;
      for (long long index = 0; index < ingredientCount; index++) {
        long long required = 0;
        if (!nextInt(required)) return 0;
        if (required == 0) continue;
        const long long possible = bought[index] * 10 / required;
        if (limit < 0 || possible < limit) limit = possible;
      }
      if (limit < 0) limit = 0;
      if (limit > bestCount) {
        bestCount = limit;
        bestRecipe = recipe;
      }
    }
    std::printf("%lld %lld\n", bestRecipe, bestCount);
  }
  return 0;
}
