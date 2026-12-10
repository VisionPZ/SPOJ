#include <algorithm>
#include <cmath>
#include <cstdio>

static int layerCount;
static int best;
static int minimumVolume[11];
static int minimumSide[11];

static void search(int remaining, int volumeLeft, int area, int maxRadius, int maxHeight) {
  if (remaining == 0) {
    if (volumeLeft == 0 && area < best) best = area;
    return;
  }
  if (volumeLeft < minimumVolume[remaining]) return;
  if (area + minimumSide[remaining] >= best) return;
  if (2 * volumeLeft / maxRadius + area >= best) return;
  const int radiusLimit = std::min(
      maxRadius - 1, static_cast<int>(std::sqrt(static_cast<double>(volumeLeft))));
  for (int radius = radiusLimit; radius >= remaining; radius--) {
    const int baseArea = (remaining == layerCount) ? radius * radius : 0;
    const int heightLimit = std::min(maxHeight - 1, volumeLeft / (radius * radius));
    for (int height = heightLimit; height >= remaining; height--) {
      search(remaining - 1, volumeLeft - radius * radius * height,
             area + baseArea + 2 * radius * height, radius, height);
    }
  }
}

int main() {
  for (int count = 1; count <= 10; count++) {
    minimumVolume[count] = minimumVolume[count - 1] + count * count * count;
    minimumSide[count] = minimumSide[count - 1] + 2 * count * count;
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int volume, layers;
    if (std::scanf("%d %d", &volume, &layers) != 2) return 0;
    layerCount = layers;
    best = 1000000000;
    search(layers, volume, 0, 100000, 100000);
    std::printf("%d\n", best == 1000000000 ? 0 : best);
  }
  return 0;
}
