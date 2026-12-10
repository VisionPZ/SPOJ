#include <algorithm>
#include <cstdio>
#include <cstring>
#include <utility>
#include <vector>

static const int maxLevel = 3000;

enum InstructionType { addition, output, jump, condition, end };

struct Instruction {
  InstructionType type;
  int variable;
  long long value;
  int target;
};

struct State {
  int position;
  long long time;
  long long variables[26];
};

static std::vector<Instruction> program;
static int sentenceAt[maxLevel + 1];

static bool advance(State &state) {
  state.time++;
  const Instruction &instruction = program[state.position];
  switch (instruction.type) {
    case end:
      return false;
    case output:
      state.position++;
      break;
    case addition:
      state.variables[instruction.variable] += instruction.value;
      state.position++;
      break;
    case jump:
      state.position = instruction.target;
      break;
    default:
      state.position = state.variables[instruction.variable] == instruction.value
          ? instruction.target
          : state.position + 1;
      break;
  }
  return true;
}

static long long analyze() {
  const int count = static_cast<int>(program.size());
  State state{};
  std::vector<char> seen(count);
  while (true) {
    const State phaseStart = state;
    std::fill(seen.begin(), seen.end(), 0);
    while (!seen[state.position]) {
      seen[state.position] = 1;
      if (!advance(state)) return state.time;
    }
    State cycleStart = phaseStart;
    while (cycleStart.position != state.position) advance(cycleStart);
    state = cycleStart;
    long long increment[26] = {};
    std::vector<int> conditionVariable;
    std::vector<long long> conditionTarget;
    std::vector<long long> conditionValue;
    long long cycleLength = 0;
    do {
      const Instruction &instruction = program[state.position];
      if (instruction.type == addition) increment[instruction.variable] += instruction.value;
      if (instruction.type == condition) {
        conditionVariable.push_back(instruction.variable);
        conditionTarget.push_back(instruction.value);
        conditionValue.push_back(state.variables[instruction.variable]);
      }
      advance(state);
      cycleLength++;
    } while (state.position != cycleStart.position);
    state = cycleStart;
    const long long never = 1LL << 62;
    long long skip = never;
    for (std::size_t index = 0; index < conditionVariable.size(); index++) {
      const int variable = conditionVariable[index];
      const long long target = conditionTarget[index];
      const long long current = conditionValue[index];
      const long long step = increment[variable];
      if (step == 0 || current > target) continue;
      if (current == target) {
        skip = 1;
        break;
      }
      if ((target - current) % step == 0) {
        skip = std::min(skip, (target - current) / step);
      }
    }
    if (skip == never) return -1;
    state.time += skip * cycleLength;
    for (int index = 0; index < 26; index++) {
      state.variables[index] += increment[index] * skip;
    }
  }
}

int main() {
  for (int level = 0; level <= maxLevel; level++) sentenceAt[level] = -1;
  char line[64];
  std::vector<std::pair<int, Instruction>> sentences;
  while (std::fgets(line, sizeof(line), stdin)) {
    int length = static_cast<int>(std::strlen(line));
    while (length > 0 && (line[length - 1] == '\n' || line[length - 1] == '\r')) {
      line[--length] = 0;
    }
    if (length == 0) continue;
    int level;
    char body[48];
    if (std::sscanf(line, "%d %47[^\n]", &level, body) != 2) continue;
    Instruction instruction{};
    if (std::strncmp(body, "IF ", 3) == 0) {
      char variable;
      long long value;
      int target;
      std::sscanf(body, "IF %c=%lld GO %d", &variable, &value, &target);
      instruction.type = condition;
      instruction.variable = variable - 'A';
      instruction.value = value;
      instruction.target = target;
    } else if (std::strncmp(body, "GO ", 3) == 0) {
      int target;
      std::sscanf(body, "GO %d", &target);
      instruction.type = jump;
      instruction.target = target;
    } else if (std::strncmp(body, "END", 3) == 0) {
      instruction.type = end;
    } else if (body[1] == '?') {
      instruction.type = output;
      instruction.variable = body[0] - 'A';
    } else {
      char variable;
      long long value;
      std::sscanf(body, "%c+%lld", &variable, &value);
      instruction.type = addition;
      instruction.variable = variable - 'A';
      instruction.value = value;
    }
    sentences.emplace_back(level, instruction);
  }
  std::sort(sentences.begin(), sentences.end(),
            [](const auto &first, const auto &second) { return first.first < second.first; });
  for (int index = 0; index < static_cast<int>(sentences.size()); index++) {
    sentenceAt[sentences[index].first] = index;
    program.push_back(sentences[index].second);
  }
  for (Instruction &instruction : program) {
    if (instruction.type == jump || instruction.type == condition) {
      instruction.target = sentenceAt[instruction.target];
    }
  }
  if (program.empty()) return 0;
  std::printf("%lld\n", analyze());
  return 0;
}
