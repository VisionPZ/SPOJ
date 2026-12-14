#include <cmath>
#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) {
    return 0;
  }
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    long double brotherX, brotherY, johnnyX, johnnyY, brotherRadius, squareSide;
    if (std::scanf("%Lf %Lf %Lf %Lf %Lf %Lf", &brotherX, &brotherY, &johnnyX,
                   &johnnyY, &brotherRadius, &squareSide) != 6) {
      return 0;
    }
    long double offsetX = johnnyX - brotherX;
    long double offsetY = johnnyY - brotherY;
    long double centerDistance = std::sqrt(offsetX * offsetX + offsetY * offsetY);
    long double johnnyRadius = squareSide / std::sqrt(2.0L);
    long double radiusSum = brotherRadius + johnnyRadius;
    long double radiusGap = std::fabs(brotherRadius - johnnyRadius);
    if (centerDistance >= radiusSum || centerDistance <= radiusGap) {
      std::printf("%d. No problem\n", caseIndex);
      continue;
    }
    long double sumFactor = (radiusSum - centerDistance) * (radiusSum + centerDistance);
    long double gapFactor = (centerDistance - radiusGap) * (centerDistance + radiusGap);
    long double wallLength = std::sqrt(sumFactor * gapFactor) / centerDistance;
    std::printf("%d. %.3Lf\n", caseIndex, wallLength);
  }
  return 0;
}
