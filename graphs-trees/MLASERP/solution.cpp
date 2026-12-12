#include <cstdio>
#include <deque>
#include <string>
#include <vector>

int main() {
  int width = 0;
  int height = 0;
  if (std::scanf("%d %d", &width, &height) != 2) return 0;
  std::vector<std::string> grid(height, std::string(width, '.'));
  int startRow = -1;
  int startColumn = -1;
  int targetRow = -1;
  int targetColumn = -1;
  for (int row = 0; row < height; row++) {
    for (int column = 0; column < width; column++) {
      int symbol = 0;
      do {
        symbol = std::getchar();
      } while (symbol == ' ' || symbol == '\n' || symbol == '\r' || symbol == '\t');
      if (symbol == EOF) return 0;
      grid[row][column] = static_cast<char>(symbol);
      if (symbol != 'C') continue;
      if (startRow < 0) {
        startRow = row;
        startColumn = column;
      } else {
        targetRow = row;
        targetColumn = column;
      }
    }
  }
  if (targetRow < 0) return 0;
  const int rowStep[4] = {-1, 0, 1, 0};
  const int columnStep[4] = {0, 1, 0, -1};
  const int infinity = 1000000000;
  std::vector<int> distance(width * height * 4, infinity);
  std::deque<int> pending;
  for (int direction = 0; direction < 4; direction++) {
    int state = ((startRow * width) + startColumn) * 4 + direction;
    distance[state] = 0;
    pending.push_back(state);
  }
  while (!pending.empty()) {
    int state = pending.front();
    pending.pop_front();
    int cell = state / 4;
    int direction = state % 4;
    int row = cell / width;
    int column = cell % width;
    int cost = distance[state];
    int nextRow = row + rowStep[direction];
    int nextColumn = column + columnStep[direction];
    if (nextRow >= 0 && nextRow < height && nextColumn >= 0 && nextColumn < width &&
        grid[nextRow][nextColumn] != '*') {
      int nextState = ((nextRow * width) + nextColumn) * 4 + direction;
      if (distance[nextState] > cost) {
        distance[nextState] = cost;
        pending.push_front(nextState);
      }
    }
    for (int turn = 1; turn <= 3; turn += 2) {
      int nextDirection = (direction + turn) % 4;
      int nextState = cell * 4 + nextDirection;
      if (distance[nextState] > cost + 1) {
        distance[nextState] = cost + 1;
        pending.push_back(nextState);
      }
    }
  }
  int answer = infinity;
  for (int direction = 0; direction < 4; direction++) {
    int value = distance[((targetRow * width) + targetColumn) * 4 + direction];
    if (value < answer) answer = value;
  }
  std::printf("%d\n", answer);
  return 0;
}
