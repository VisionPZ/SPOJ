#include <bits/stdc++.h>
using namespace std;

struct Big {
    static const long long BASE = 1000000000LL;
    vector<int> digit;

    Big() {}
    explicit Big(unsigned long long value) {
        while (value) {
            digit.push_back((int)(value % BASE));
            value /= BASE;
        }
    }

    void trim() {
        while (!digit.empty() && digit.back() == 0) digit.pop_back();
    }

    void multiplySmall(long long factor) {
        if (factor == 0 || digit.empty()) {
            digit.clear();
            return;
        }
        unsigned long long carry = 0;
        for (size_t i = 0; i < digit.size(); i++) {
            unsigned __int128 current = (unsigned __int128)(unsigned int)digit[i] * (unsigned long long)factor + carry;
            digit[i] = (int)(current % (unsigned __int128)BASE);
            carry = (unsigned long long)(current / (unsigned __int128)BASE);
        }
        while (carry) {
            digit.push_back((int)(carry % (unsigned long long)BASE));
            carry /= (unsigned long long)BASE;
        }
        trim();
    }

    static Big multiply(const Big &left, const Big &right) {
        Big result;
        if (left.digit.empty() || right.digit.empty()) return result;
        result.digit.assign(left.digit.size() + right.digit.size(), 0);
        for (size_t i = 0; i < left.digit.size(); i++) {
            unsigned long long carry = 0;
            unsigned long long currentLeft = (unsigned long long)(unsigned int)left.digit[i];
            for (size_t j = 0; j < right.digit.size(); j++) {
                unsigned __int128 current = (unsigned __int128)currentLeft * (unsigned int)right.digit[j]
                                          + (unsigned int)result.digit[i + j] + carry;
                result.digit[i + j] = (int)(current % (unsigned __int128)BASE);
                carry = (unsigned long long)(current / (unsigned __int128)BASE);
            }
            size_t position = i + right.digit.size();
            while (carry) {
                unsigned __int128 current = (unsigned __int128)(unsigned int)result.digit[position] + carry;
                result.digit[position] = (int)(current % (unsigned __int128)BASE);
                carry = (unsigned long long)(current / (unsigned __int128)BASE);
                position++;
            }
        }
        result.trim();
        return result;
    }

    void addSigned(long long value) {
        if (value >= 0) {
            unsigned long long carry = (unsigned long long)value;
            size_t position = 0;
            while (carry) {
                if (position >= digit.size()) digit.push_back(0);
                unsigned __int128 current = (unsigned __int128)(unsigned int)digit[position] + carry;
                digit[position] = (int)(current % (unsigned __int128)BASE);
                carry = (unsigned long long)(current / (unsigned __int128)BASE);
                position++;
            }
        } else {
            unsigned long long borrow = (unsigned long long)(-(value + 1)) + 1ULL;
            size_t position = 0;
            while (borrow) {
                unsigned int current = (unsigned int)digit[position];
                unsigned int take = (unsigned int)(borrow % (unsigned long long)BASE);
                borrow /= (unsigned long long)BASE;
                if (current >= take) {
                    digit[position] = (int)(current - take);
                } else {
                    digit[position] = (int)((unsigned long long)current + (unsigned long long)BASE - take);
                    borrow++;
                }
                position++;
            }
            trim();
        }
    }

    static int compare(const Big &left, const Big &right) {
        if (left.digit.size() != right.digit.size())
            return left.digit.size() < right.digit.size() ? -1 : 1;
        for (size_t i = left.digit.size(); i-- > 0;) {
            if (left.digit[i] != right.digit[i])
                return left.digit[i] < right.digit[i] ? -1 : 1;
        }
        return 0;
    }

    string toText() const {
        if (digit.empty()) return "0";
        string text = to_string(digit.back());
        char block[16];
        for (size_t i = digit.size() - 1; i-- > 0;) {
            snprintf(block, sizeof(block), "%09d", digit[i]);
            text += block;
        }
        return text;
    }

    static Big fromUnsigned128(unsigned __int128 value) {
        Big result;
        while (value) {
            result.digit.push_back((int)(value % (unsigned __int128)BASE));
            value /= (unsigned __int128)BASE;
        }
        return result;
    }
};

static const unsigned __int128 CAP_SAT = (unsigned __int128)1000000000000000000ULL * 10000000000000000ULL;
static const double EVAL_LOG = 31.0;

static const int VALUE_LIMIT = 10000;
static int smallestPrimeFactor[VALUE_LIMIT + 1];
static unsigned long long primeWeightA[VALUE_LIMIT + 1];
static unsigned long long primeWeightB[VALUE_LIMIT + 1];

static unsigned long long mix64(unsigned long long x) {
    x += 0x9e3779b97f4a7c15ULL;
    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
    x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
    return x ^ (x >> 31);
}

static void initializeHashWeights() {
    for (int i = 0; i <= VALUE_LIMIT; i++) smallestPrimeFactor[i] = i;
    for (int i = 2; i * i <= VALUE_LIMIT; i++) {
        if (smallestPrimeFactor[i] == i) {
            for (int j = i * i; j <= VALUE_LIMIT; j += i)
                if (smallestPrimeFactor[j] == j) smallestPrimeFactor[j] = i;
        }
    }
    for (int i = 2; i <= VALUE_LIMIT; i++) {
        if (smallestPrimeFactor[i] == i) {
            primeWeightA[i] = mix64((unsigned long long)i * 1000003ULL + 17ULL);
            primeWeightB[i] = mix64((unsigned long long)i * 7000003ULL + 91ULL);
        }
    }
}

static void valueHash(unsigned long long value, unsigned long long &hashA, unsigned long long &hashB) {
    hashA = 0;
    hashB = 0;
    while (value > 1) {
        int prime = smallestPrimeFactor[value];
        int exponent = 0;
        while (value % (unsigned long long)prime == 0) {
            value /= (unsigned long long)prime;
            exponent++;
        }
        hashA += (unsigned long long)exponent * primeWeightA[prime];
        hashB += (unsigned long long)exponent * primeWeightB[prime];
    }
}

struct Solver {
    int positiveCount;
    int negativeCount;
    int zeroCount;
    vector<long long> positives;
    vector<long long> negatives;
    vector<long long> positivePrefix;
    vector<long long> negativePrefix;
    vector<long long> adjacentPairSuffix;
    vector<double> positiveLogSuffix;
    vector<double> negativeLogSuffix;
    vector<unsigned __int128> positiveCapSuffix;
    vector<unsigned __int128> negativeCapSuffix;
    vector<Big> positiveBigSuffix;
    vector<Big> negativeBigSuffix;
    vector<unsigned long long> positiveHashA;
    vector<unsigned long long> positiveHashB;
    vector<unsigned long long> negativeHashA;
    vector<unsigned long long> negativeHashB;
    int targetGroups;

    long long pairSum(int from, int to) const {
        if (to - from < 2) return 0;
        return adjacentPairSuffix[from] - adjacentPairSuffix[to];
    }

    template <typename Emit>
    void enumerateCandidates(Emit emit) const {
        int extraGroups = targetGroups - 1;
        if (extraGroups == 0) {
            if (zeroCount == 0) {
                bool negativeSign = (negativeCount & 1) != 0;
                emit(0, 0, 0, negativeSign);
            }
            return;
        }
        if (zeroCount == 0) {
            int blockBudget = extraGroups;
            int maxPositives = min(positiveCount, blockBudget);
            for (int takenPositives = 0; takenPositives <= maxPositives; takenPositives++) {
                int low = max(0, blockBudget - takenPositives);
                int high = min(negativeCount, 2 * (blockBudget - takenPositives));
                for (int takenNegatives = low; takenNegatives <= high; takenNegatives++) {
                    if (takenPositives >= positiveCount && takenNegatives >= negativeCount) continue;
                    int singleNegatives = 2 * (blockBudget - takenPositives) - takenNegatives;
                    long long smallScore = positivePrefix[takenPositives] - negativePrefix[singleNegatives]
                                         + pairSum(singleNegatives, takenNegatives);
                    bool negativeSign = ((negativeCount - takenNegatives) & 1) != 0;
                    emit(takenPositives, takenNegatives, smallScore, negativeSign);
                }
            }
        } else {
            int maxPositives = min(positiveCount, extraGroups - 1);
            for (int takenPositives = 0; takenPositives <= maxPositives; takenPositives++) {
                int maxBlockNegatives = min(negativeCount, 2 * (extraGroups - takenPositives));
                for (int blockNegatives = 0; blockNegatives <= maxBlockNegatives; blockNegatives++) {
                    int halfCount = (blockNegatives + 1) / 2;
                    int nonzeroBlocks = max(extraGroups - zeroCount, takenPositives + halfCount);
                    if (nonzeroBlocks > extraGroups - 1) continue;
                    int singleNegatives = 2 * (nonzeroBlocks - takenPositives) - blockNegatives;
                    if (singleNegatives < 0 || singleNegatives > blockNegatives) continue;
                    for (int absorbed = 0; absorbed <= 1; absorbed++) {
                        int takenNegatives = blockNegatives + absorbed;
                        if (takenNegatives > negativeCount) continue;
                        if (takenPositives >= positiveCount && takenNegatives >= negativeCount) continue;
                        long long blockScore;
                        if (absorbed == 0) {
                            blockScore = -negativePrefix[singleNegatives] + pairSum(singleNegatives, takenNegatives);
                        } else {
                            blockScore = -negativePrefix[singleNegatives] + pairSum(singleNegatives + 1, takenNegatives);
                        }
                        long long smallScore = positivePrefix[takenPositives] + blockScore;
                        bool negativeSign = ((negativeCount - takenNegatives) & 1) != 0;
                        emit(takenPositives, takenNegatives, smallScore, negativeSign);
                    }
                }
            }
        }
    }

    bool bestSmallCase(long long &bestScore) const {
        bool found = false;
        if (zeroCount == 0) {
            int blockCount = targetGroups;
            if (blockCount < positiveCount) return false;
            int remaining = blockCount - positiveCount;
            int singleNegatives = 2 * remaining - negativeCount;
            if (singleNegatives < 0 || singleNegatives > negativeCount) return false;
            if (((negativeCount - singleNegatives) & 1) != 0) return false;
            int pairCount = (negativeCount - singleNegatives) / 2;
            if (singleNegatives + pairCount != remaining) return false;
            long long score = positivePrefix[positiveCount] - negativePrefix[singleNegatives]
                            + pairSum(singleNegatives, negativeCount);
            bestScore = score;
            found = true;
            return found;
        }
        vector<long long> positiveDescending(positives.rbegin(), positives.rend());
        vector<long long> negativeDescending(negatives.rbegin(), negatives.rend());
        vector<long long> options;
        options.reserve(positiveDescending.size() + negativeDescending.size() / 2);
        for (long long value : positiveDescending) options.push_back(value);
        for (size_t i = 0; i + 1 < negativeDescending.size(); i += 2)
            options.push_back(negativeDescending[i] * negativeDescending[i + 1]);
        sort(options.begin(), options.end(), greater<long long>());
        vector<long long> optionPrefix(options.size() + 1, 0);
        for (size_t i = 0; i < options.size(); i++) optionPrefix[i + 1] = optionPrefix[i] + options[i];
        int maximumZeroBlocks = min(zeroCount, targetGroups);
        for (int zeroBlocks = 1; zeroBlocks <= maximumZeroBlocks; zeroBlocks++) {
            int remaining = targetGroups - zeroBlocks;
            if (remaining < 0) continue;
            if (remaining <= (int)options.size()) {
                if (!found || optionPrefix[remaining] > bestScore) {
                    bestScore = optionPrefix[remaining];
                    found = true;
                }
            } else {
                int singleNegatives = 2 * (remaining - positiveCount) - negativeCount;
                if (singleNegatives < 0 || singleNegatives > negativeCount) continue;
                if (((negativeCount - singleNegatives) & 1) != 0) continue;
                int pairCount = (negativeCount - singleNegatives) / 2;
                if (singleNegatives + pairCount != remaining) continue;
                long long score = positivePrefix[positiveCount] - negativePrefix[singleNegatives]
                                + pairSum(singleNegatives, negativeCount);
                if (!found || score > bestScore) {
                    bestScore = score;
                    found = true;
                }
            }
        }
        return found;
    }

    void addCandidateStats(int takenPositives, int takenNegatives, long long smallScore, bool negativeSign,
                           double &positiveBestLog, bool &havePositive,
                           double &negativeBestLog, bool &haveNegative,
                           bool &havePositiveExact, __int128 &positiveBestExact,
                           bool &haveNegativeExact, __int128 &negativeBestExact) const {
        double logValue = positiveLogSuffix[takenPositives] + negativeLogSuffix[takenNegatives];
        if (!negativeSign) {
            havePositive = true;
            if (logValue > positiveBestLog) positiveBestLog = logValue;
            if (logValue <= EVAL_LOG) {
                unsigned __int128 product = (unsigned __int128)positiveCapSuffix[takenPositives]
                                          * negativeCapSuffix[takenNegatives];
                __int128 score = (__int128)product + (__int128)smallScore;
                if (!havePositiveExact || score > positiveBestExact) {
                    positiveBestExact = score;
                    havePositiveExact = true;
                }
            }
        } else {
            haveNegative = true;
            if (logValue < negativeBestLog) negativeBestLog = logValue;
            if (logValue <= EVAL_LOG) {
                unsigned __int128 product = (unsigned __int128)positiveCapSuffix[takenPositives]
                                          * negativeCapSuffix[takenNegatives];
                __int128 score = -(__int128)product + (__int128)smallScore;
                if (!haveNegativeExact || score > negativeBestExact) {
                    negativeBestExact = score;
                    haveNegativeExact = true;
                }
            }
        }
    }

    string solve(long long groupCount) {
        targetGroups = (int)groupCount;
        positivePrefix.assign(positiveCount + 1, 0);
        for (int i = 0; i < positiveCount; i++) positivePrefix[i + 1] = positivePrefix[i] + positives[i];
        negativePrefix.assign(negativeCount + 1, 0);
        for (int i = 0; i < negativeCount; i++) negativePrefix[i + 1] = negativePrefix[i] + negatives[i];
        adjacentPairSuffix.assign(negativeCount + 2, 0);
        for (int i = negativeCount - 2; i >= 0; i--)
            adjacentPairSuffix[i] = adjacentPairSuffix[i + 2] + negatives[i] * negatives[i + 1];
        positiveLogSuffix.assign(positiveCount + 1, 0.0);
        for (int i = positiveCount - 1; i >= 0; i--)
            positiveLogSuffix[i] = positiveLogSuffix[i + 1] + log10((double)positives[i]);
        negativeLogSuffix.assign(negativeCount + 1, 0.0);
        for (int i = negativeCount - 1; i >= 0; i--)
            negativeLogSuffix[i] = negativeLogSuffix[i + 1] + log10((double)negatives[i]);
        positiveCapSuffix.assign(positiveCount + 1, 1);
        for (int i = positiveCount - 1; i >= 0; i--) {
            unsigned __int128 product = positiveCapSuffix[i + 1] * (unsigned long long)positives[i];
            positiveCapSuffix[i] = product >= CAP_SAT ? CAP_SAT : product;
        }
        negativeCapSuffix.assign(negativeCount + 1, 1);
        for (int i = negativeCount - 1; i >= 0; i--) {
            unsigned __int128 product = negativeCapSuffix[i + 1] * (unsigned long long)negatives[i];
            negativeCapSuffix[i] = product >= CAP_SAT ? CAP_SAT : product;
        }
        positiveHashA.assign(positiveCount + 1, 0);
        positiveHashB.assign(positiveCount + 1, 0);
        for (int i = 0; i < positiveCount; i++) {
            unsigned long long hashA, hashB;
            valueHash((unsigned long long)positives[i], hashA, hashB);
            positiveHashA[i + 1] = positiveHashA[i] + hashA;
            positiveHashB[i + 1] = positiveHashB[i] + hashB;
        }
        negativeHashA.assign(negativeCount + 1, 0);
        negativeHashB.assign(negativeCount + 1, 0);
        for (int i = 0; i < negativeCount; i++) {
            unsigned long long hashA, hashB;
            valueHash((unsigned long long)negatives[i], hashA, hashB);
            negativeHashA[i + 1] = negativeHashA[i] + hashA;
            negativeHashB[i + 1] = negativeHashB[i] + hashB;
        }

        double positiveBestLog = -1.0;
        double negativeBestLog = numeric_limits<double>::infinity();
        bool havePositive = false, haveNegative = false;
        bool havePositiveExact = false, haveNegativeExact = false;
        __int128 positiveBestExact = 0, negativeBestExact = 0;

        enumerateCandidates([&](int takenPositives, int takenNegatives, long long smallScore, bool negativeSign) {
            addCandidateStats(takenPositives, takenNegatives, smallScore, negativeSign,
                              positiveBestLog, havePositive, negativeBestLog, haveNegative,
                              havePositiveExact, positiveBestExact, haveNegativeExact, negativeBestExact);
        });

        long long smallCaseScore = 0;
        bool haveSmallCase = bestSmallCase(smallCaseScore);

        bool positiveHuge = havePositive && positiveBestLog > EVAL_LOG;
        if (positiveHuge) {
            positiveBigSuffix.assign(positiveCount + 1, Big());
            positiveBigSuffix[positiveCount] = Big(1);
            for (int i = positiveCount - 1; i >= 0; i--) {
                positiveBigSuffix[i] = positiveBigSuffix[i + 1];
                positiveBigSuffix[i].multiplySmall(positives[i]);
            }
            negativeBigSuffix.assign(negativeCount + 1, Big());
            negativeBigSuffix[negativeCount] = Big(1);
            for (int i = negativeCount - 1; i >= 0; i--) {
                negativeBigSuffix[i] = negativeBigSuffix[i + 1];
                negativeBigSuffix[i].multiplySmall(negatives[i]);
            }
            double threshold = positiveBestLog - 1e-6;
            vector<long long> groupBestScore;
            vector<int> groupPositive;
            vector<int> groupNegative;
            vector<unsigned long long> groupHashB;
            unordered_map<unsigned long long, vector<int>> groups;
            enumerateCandidates([&](int takenPositives, int takenNegatives, long long smallScore, bool negativeSign) {
                if (negativeSign) return;
                double logValue = positiveLogSuffix[takenPositives] + negativeLogSuffix[takenNegatives];
                if (logValue < threshold) return;
                unsigned long long keyA = positiveHashA[takenPositives] + negativeHashA[takenNegatives];
                unsigned long long keyB = positiveHashB[takenPositives] + negativeHashB[takenNegatives];
                int found = -1;
                for (int index : groups[keyA]) {
                    if (groupHashB[index] == keyB) { found = index; break; }
                }
                if (found < 0) {
                    found = (int)groupBestScore.size();
                    groupBestScore.push_back(smallScore);
                    groupPositive.push_back(takenPositives);
                    groupNegative.push_back(takenNegatives);
                    groupHashB.push_back(keyB);
                    groups[keyA].push_back(found);
                } else if (smallScore > groupBestScore[found]) {
                    groupBestScore[found] = smallScore;
                }
            });
            Big best;
            bool haveBest = false;
            for (size_t index = 0; index < groupBestScore.size(); index++) {
                Big value = Big::multiply(positiveBigSuffix[groupPositive[index]], negativeBigSuffix[groupNegative[index]]);
                value.addSigned(groupBestScore[index]);
                if (!haveBest || Big::compare(value, best) > 0) {
                    best = value;
                    haveBest = true;
                }
            }
            return best.toText();
        }

        if (!havePositive && haveNegative && negativeBestLog > EVAL_LOG) {
            negativeBigSuffix.assign(negativeCount + 1, Big());
            negativeBigSuffix[negativeCount] = Big(1);
            for (int i = negativeCount - 1; i >= 0; i--) {
                negativeBigSuffix[i] = negativeBigSuffix[i + 1];
                negativeBigSuffix[i].multiplySmall(negatives[i]);
            }
            positiveBigSuffix.assign(positiveCount + 1, Big());
            positiveBigSuffix[positiveCount] = Big(1);
            for (int i = positiveCount - 1; i >= 0; i--) {
                positiveBigSuffix[i] = positiveBigSuffix[i + 1];
                positiveBigSuffix[i].multiplySmall(positives[i]);
            }
            double threshold = negativeBestLog + 1e-6;
            vector<long long> groupBestScore;
            vector<int> groupPositive;
            vector<int> groupNegative;
            vector<unsigned long long> groupHashB;
            unordered_map<unsigned long long, vector<int>> groups;
            enumerateCandidates([&](int takenPositives, int takenNegatives, long long smallScore, bool negativeSign) {
                if (!negativeSign) return;
                double logValue = positiveLogSuffix[takenPositives] + negativeLogSuffix[takenNegatives];
                if (logValue > threshold) return;
                unsigned long long keyA = positiveHashA[takenPositives] + negativeHashA[takenNegatives];
                unsigned long long keyB = positiveHashB[takenPositives] + negativeHashB[takenNegatives];
                int found = -1;
                for (int index : groups[keyA]) {
                    if (groupHashB[index] == keyB) { found = index; break; }
                }
                if (found < 0) {
                    found = (int)groupBestScore.size();
                    groupBestScore.push_back(smallScore);
                    groupPositive.push_back(takenPositives);
                    groupNegative.push_back(takenNegatives);
                    groupHashB.push_back(keyB);
                    groups[keyA].push_back(found);
                } else if (smallScore > groupBestScore[found]) {
                    groupBestScore[found] = smallScore;
                }
            });
            Big bestMagnitude;
            bool haveBest = false;
            for (size_t index = 0; index < groupBestScore.size(); index++) {
                Big value = Big::multiply(positiveBigSuffix[groupPositive[index]], negativeBigSuffix[groupNegative[index]]);
                value.addSigned(-groupBestScore[index]);
                if (!haveBest || Big::compare(value, bestMagnitude) < 0) {
                    bestMagnitude = value;
                    haveBest = true;
                }
            }
            if (haveSmallCase) {
                return to_string(smallCaseScore);
            }
            string text = bestMagnitude.toText();
            if (text != "0") text = "-" + text;
            return text;
        }

        __int128 bestScore = 0;
        bool haveBest = false;
        if (havePositiveExact) { bestScore = positiveBestExact; haveBest = true; }
        if (haveNegativeExact) {
            if (!haveBest || negativeBestExact > bestScore) {
                bestScore = negativeBestExact;
                haveBest = true;
            }
        }
        if (haveSmallCase) {
            __int128 candidate = (__int128)smallCaseScore;
            if (!haveBest || candidate > bestScore) {
                bestScore = candidate;
                haveBest = true;
            }
        }
        if (!haveBest) return "0";
        if (bestScore < 0) {
            unsigned __int128 magnitude = (unsigned __int128)(-(bestScore + 1)) + 1;
            return "-" + Big::fromUnsigned128(magnitude).toText();
        }
        return Big::fromUnsigned128((unsigned __int128)bestScore).toText();
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    initializeHashWeights();
    string inputData((istreambuf_iterator<char>(cin)), istreambuf_iterator<char>());
    size_t position = 0;
    size_t length = inputData.size();
    auto nextInt = [&]() -> long long {
        while (position < length && (inputData[position] < '0' || inputData[position] > '9') && inputData[position] != '-')
            position++;
        int signValue = 1;
        if (position < length && inputData[position] == '-') {
            signValue = -1;
            position++;
        }
        long long value = 0;
        while (position < length && inputData[position] >= '0' && inputData[position] <= '9') {
            value = value * 10 + (inputData[position] - '0');
            position++;
        }
        return signValue * value;
    };
    long long caseCount = nextInt();
    string output;
    for (long long caseIndex = 0; caseIndex < caseCount; caseIndex++) {
        int bulletCount = (int)nextInt();
        long long groupCount = nextInt();
        Solver solver;
        solver.positives.clear();
        solver.negatives.clear();
        solver.zeroCount = 0;
        for (int i = 0; i < bulletCount; i++) {
            long long value = nextInt();
            if (value > 0) solver.positives.push_back(value);
            else if (value < 0) solver.negatives.push_back(-value);
            else solver.zeroCount++;
        }
        sort(solver.positives.begin(), solver.positives.end());
        sort(solver.negatives.begin(), solver.negatives.end());
        solver.positiveCount = (int)solver.positives.size();
        solver.negativeCount = (int)solver.negatives.size();
        output += solver.solve(groupCount);
        output += '\n';
        if (output.size() > (1 << 20)) {
            fwrite(output.data(), 1, output.size(), stdout);
            output.clear();
        }
    }
    fwrite(output.data(), 1, output.size(), stdout);
    return 0;
}
