#include <algorithm>
#include <cstdio>
#include <cstring>
#include <vector>

static const int coordinateSpan = 2401;
static const int coordinateOffset = 1200;
static const int maxBoundaries = 201;

static int difference[maxBoundaries][maxBoundaries][maxBoundaries];
static int xCoordinate[100];
static int yCoordinate[100];
static int zCoordinate[100];
static int radius[100];

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int cubeCount;
    if (std::scanf("%d", &cubeCount) != 1) return 0;
    std::vector<int> xs, ys, zs;
    for (int index = 0; index < cubeCount; index++) {
      if (std::scanf("%d %d %d %d", &xCoordinate[index], &yCoordinate[index],
                     &zCoordinate[index], &radius[index]) != 4) return 0;
      xs.push_back(xCoordinate[index] - radius[index]);
      xs.push_back(xCoordinate[index] + radius[index]);
      ys.push_back(yCoordinate[index] - radius[index]);
      ys.push_back(yCoordinate[index] + radius[index]);
      zs.push_back(zCoordinate[index] - radius[index]);
      zs.push_back(zCoordinate[index] + radius[index]);
    }
    std::sort(xs.begin(), xs.end());
    xs.erase(std::unique(xs.begin(), xs.end()), xs.end());
    std::sort(ys.begin(), ys.end());
    ys.erase(std::unique(ys.begin(), ys.end()), ys.end());
    std::sort(zs.begin(), zs.end());
    zs.erase(std::unique(zs.begin(), zs.end()), zs.end());
    static int xIndex[coordinateSpan];
    static int yIndex[coordinateSpan];
    static int zIndex[coordinateSpan];
    std::memset(xIndex, 0, sizeof(xIndex));
    std::memset(yIndex, 0, sizeof(yIndex));
    std::memset(zIndex, 0, sizeof(zIndex));
    for (int index = 0; index < static_cast<int>(xs.size()); index++) {
      xIndex[xs[index] + coordinateOffset] = index;
    }
    for (int index = 0; index < static_cast<int>(ys.size()); index++) {
      yIndex[ys[index] + coordinateOffset] = index;
    }
    for (int index = 0; index < static_cast<int>(zs.size()); index++) {
      zIndex[zs[index] + coordinateOffset] = index;
    }
    const int xCount = static_cast<int>(xs.size());
    const int yCount = static_cast<int>(ys.size());
    const int zCount = static_cast<int>(zs.size());
    for (int x = 0; x < xCount; x++) {
      for (int y = 0; y < yCount; y++) {
        std::memset(difference[x][y], 0, sizeof(int) * zCount);
      }
    }
    for (int index = 0; index < cubeCount; index++) {
      const int x0 = xIndex[xCoordinate[index] - radius[index] + coordinateOffset];
      const int x1 = xIndex[xCoordinate[index] + radius[index] + coordinateOffset];
      const int y0 = yIndex[yCoordinate[index] - radius[index] + coordinateOffset];
      const int y1 = yIndex[yCoordinate[index] + radius[index] + coordinateOffset];
      const int z0 = zIndex[zCoordinate[index] - radius[index] + coordinateOffset];
      const int z1 = zIndex[zCoordinate[index] + radius[index] + coordinateOffset];
      difference[x0][y0][z0] += 1;
      difference[x1][y0][z0] -= 1;
      difference[x0][y1][z0] -= 1;
      difference[x0][y0][z1] -= 1;
      difference[x1][y1][z0] += 1;
      difference[x1][y0][z1] += 1;
      difference[x0][y1][z1] += 1;
      difference[x1][y1][z1] -= 1;
    }
    for (int x = 0; x < xCount; x++) {
      for (int y = 0; y < yCount; y++) {
        for (int z = 1; z < zCount; z++) {
          difference[x][y][z] += difference[x][y][z - 1];
        }
      }
    }
    for (int x = 0; x < xCount; x++) {
      for (int z = 0; z < zCount; z++) {
        for (int y = 1; y < yCount; y++) {
          difference[x][y][z] += difference[x][y - 1][z];
        }
      }
    }
    for (int y = 0; y < yCount; y++) {
      for (int z = 0; z < zCount; z++) {
        for (int x = 1; x < xCount; x++) {
          difference[x][y][z] += difference[x - 1][y][z];
        }
      }
    }
    long long volume = 0;
    for (int x = 0; x + 1 < xCount; x++) {
      for (int y = 0; y + 1 < yCount; y++) {
        for (int z = 0; z + 1 < zCount; z++) {
          if (difference[x][y][z] > 0) {
            volume += static_cast<long long>(xs[x + 1] - xs[x]) *
                      (ys[y + 1] - ys[y]) * (zs[z + 1] - zs[z]);
          }
        }
      }
    }
    std::printf("%lld\n", volume);
  }
  return 0;
}
