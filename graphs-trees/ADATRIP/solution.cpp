#include <cstddef>
#include <cstdio>
#include <vector>

const int INF = 0x3f3f3f3f;
const int BUCKET_COUNT = 11;

static char inputBuffer[1 << 20];
static int inputLength = 0;
static int inputPosition = 0;

static int nextChar() {
    if (inputPosition == inputLength) {
        inputLength = static_cast<int>(fread(inputBuffer, 1, sizeof(inputBuffer), stdin));
        inputPosition = 0;
        if (inputLength <= 0) {
            return -1;
        }
    }
    return static_cast<unsigned char>(inputBuffer[inputPosition++]);
}

static bool readInt(int &value) {
    int character = nextChar();
    while (character != -1 && (character < '0' || character > '9')) {
        character = nextChar();
    }
    if (character == -1) {
        return false;
    }
    int result = 0;
    while (character >= '0' && character <= '9') {
        result = result * 10 + (character - '0');
        character = nextChar();
    }
    value = result;
    return true;
}

static char outputBuffer[1 << 20];
static int outputLength = 0;

static void flushOutput() {
    if (outputLength > 0) {
        fwrite(outputBuffer, 1, static_cast<std::size_t>(outputLength), stdout);
        outputLength = 0;
    }
}

static void writeInt(int value) {
    if (outputLength > (1 << 20) - 16) {
        flushOutput();
    }
    char digits[12];
    int count = 0;
    if (value == 0) {
        digits[count++] = '0';
    }
    while (value > 0) {
        digits[count++] = static_cast<char>('0' + value % 10);
        value /= 10;
    }
    while (count > 0) {
        outputBuffer[outputLength++] = digits[--count];
    }
}

static void writeSeparator(char separator) {
    if (outputLength == (1 << 20)) {
        flushOutput();
    }
    outputBuffer[outputLength++] = separator;
}

int main() {
    int n = 0;
    int m = 0;
    int q = 0;
    if (!readInt(n) || !readInt(m) || !readInt(q)) {
        return 0;
    }
    std::vector<int> edgeA(m);
    std::vector<int> edgeB(m);
    std::vector<int> edgeLength(m);
    std::vector<int> start(n + 1, 0);
    for (int i = 0; i < m; ++i) {
        if (!readInt(edgeA[i]) || !readInt(edgeB[i]) || !readInt(edgeLength[i])) {
            return 0;
        }
        ++start[edgeA[i] + 1];
        ++start[edgeB[i] + 1];
    }
    for (int i = 1; i <= n; ++i) {
        start[i] += start[i - 1];
    }
    std::vector<int> fill(start);
    std::vector<int> target(2 * m);
    std::vector<unsigned char> weight(2 * m);
    for (int i = 0; i < m; ++i) {
        int a = edgeA[i];
        int b = edgeB[i];
        int length = edgeLength[i];
        target[fill[a]] = b;
        weight[fill[a]] = static_cast<unsigned char>(length);
        ++fill[a];
        target[fill[b]] = a;
        weight[fill[b]] = static_cast<unsigned char>(length);
        ++fill[b];
    }
    std::vector<int> distance(n, INF);
    std::vector<int> cachedDistance(n, -1);
    std::vector<int> cachedCount(n, 0);
    std::vector<int> buckets[BUCKET_COUNT];
    for (int query = 0; query < q; ++query) {
        int source = 0;
        if (!readInt(source)) {
            return 0;
        }
        if (outputLength > (1 << 20) - 64) {
            flushOutput();
        }
        if (cachedDistance[source] >= 0) {
            writeInt(cachedDistance[source]);
            writeSeparator(' ');
            writeInt(cachedCount[source]);
            writeSeparator('\n');
            continue;
        }
        for (int i = 0; i < n; ++i) {
            distance[i] = INF;
        }
        for (int i = 0; i < BUCKET_COUNT; ++i) {
            buckets[i].clear();
        }
        distance[source] = 0;
        buckets[0].push_back(source);
        int current = 0;
        int pending = 1;
        while (pending > 0) {
            int index = current % BUCKET_COUNT;
            if (buckets[index].empty()) {
                ++current;
                continue;
            }
            int node = buckets[index].back();
            buckets[index].pop_back();
            --pending;
            if (distance[node] != current) {
                continue;
            }
            for (int edge = start[node]; edge < start[node + 1]; ++edge) {
                int other = target[edge];
                int candidate = current + weight[edge];
                if (candidate < distance[other]) {
                    distance[other] = candidate;
                    buckets[candidate % BUCKET_COUNT].push_back(other);
                    ++pending;
                }
            }
        }
        int best = 0;
        int count = 0;
        for (int node = 0; node < n; ++node) {
            if (distance[node] == INF) {
                continue;
            }
            if (distance[node] > best) {
                best = distance[node];
                count = 1;
            } else if (distance[node] == best) {
                ++count;
            }
        }
        cachedDistance[source] = best;
        cachedCount[source] = count;
        writeInt(best);
        writeSeparator(' ');
        writeInt(count);
        writeSeparator('\n');
    }
    flushOutput();
    return 0;
}
