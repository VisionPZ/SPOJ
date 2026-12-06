#include <stdio.h>
#include <string.h>

#define MAX_LINE 512
#define MAX_PROTEIN 512

static const char *codon_lookup(const char codon[4])
{
    if (codon[0] == 'U' && codon[1] == 'U') {
        if (codon[2] == 'U' || codon[2] == 'C') return "Phe";
        return "Leu";
    }
    if (codon[0] == 'U' && codon[1] == 'C') return "Ser";
    if (codon[0] == 'U' && codon[1] == 'A') {
        if (codon[2] == 'U' || codon[2] == 'C') return "Tyr";
        return NULL;
    }
    if (codon[0] == 'U' && codon[1] == 'G') {
        if (codon[2] == 'U' || codon[2] == 'C') return "Cys";
        if (codon[2] == 'A') return NULL;
        return "Trp";
    }
    if (codon[0] == 'C' && codon[1] == 'U') return "Leu";
    if (codon[0] == 'C' && codon[1] == 'C') return "Pro";
    if (codon[0] == 'C' && codon[1] == 'A') {
        if (codon[2] == 'U' || codon[2] == 'C') return "His";
        return "Gln";
    }
    if (codon[0] == 'C' && codon[1] == 'G') return "Arg";
    if (codon[0] == 'A' && codon[1] == 'U') {
        if (codon[2] == 'G') return "Met";
        return "Ile";
    }
    if (codon[0] == 'A' && codon[1] == 'C') return "Thr";
    if (codon[0] == 'A' && codon[1] == 'A') {
        if (codon[2] == 'U' || codon[2] == 'C') return "Asn";
        return "Lys";
    }
    if (codon[0] == 'A' && codon[1] == 'G') {
        if (codon[2] == 'U' || codon[2] == 'C') return "Ser";
        return "Arg";
    }
    if (codon[0] == 'G' && codon[1] == 'U') return "Val";
    if (codon[0] == 'G' && codon[1] == 'C') return "Ala";
    if (codon[0] == 'G' && codon[1] == 'A') {
        if (codon[2] == 'U' || codon[2] == 'C') return "Asp";
        return "Glu";
    }
    if (codon[0] == 'G' && codon[1] == 'G') return "Gly";
    return NULL;
}

static int is_stop(const char codon[4])
{
    if (codon[0] == 'U' && codon[1] == 'A' && (codon[2] == 'A' || codon[2] == 'G'))
        return 1;
    if (codon[0] == 'U' && codon[1] == 'G' && codon[2] == 'A')
        return 1;
    return 0;
}

static void to_rna(const char *dna, char *rna, int len)
{
    for (int i = 0; i < len; i++)
        rna[i] = dna[i] == 'T' ? 'U' : dna[i];
    rna[len] = 0;
}

static void reverse_str(const char *src, char *dst, int len)
{
    for (int i = 0; i < len; i++)
        dst[i] = src[len - 1 - i];
    dst[len] = 0;
}

static void complement_str(const char *src, char *dst, int len)
{
    for (int i = 0; i < len; i++) {
        switch (src[i]) {
            case 'A': dst[i] = 'T'; break;
            case 'T': dst[i] = 'A'; break;
            case 'C': dst[i] = 'G'; break;
            case 'G': dst[i] = 'C'; break;
            default:  dst[i] = src[i];
        }
    }
    dst[len] = 0;
}

static int translate_rna(const char *rna, int len, char *protein)
{
    const char *p = strstr(rna, "AUG");
    if (!p) return 0;
    int start = (int)(p - rna) + 3;
    protein[0] = 0;
    int prolen = 0;
    int found_stop = 0;
    for (int pos = start; pos + 3 <= len; pos += 3) {
        char codon[4];
        codon[0] = rna[pos];
        codon[1] = rna[pos + 1];
        codon[2] = rna[pos + 2];
        codon[3] = 0;
        if (is_stop(codon)) { found_stop = 1; break; }
        const char *aa = codon_lookup(codon);
        if (!aa) return 0;
        if (prolen > 0) { protein[prolen] = '-'; prolen++; }
        int aalen = (int)strlen(aa);
        memcpy(protein + prolen, aa, aalen);
        prolen += aalen;
        protein[prolen] = 0;
    }
    return found_stop && prolen > 0;
}

static int try_translate(const char *dna, int len, char *protein)
{
    char buf1[MAX_LINE];
    char buf2[MAX_LINE];

    to_rna(dna, buf1, len);
    if (translate_rna(buf1, len, protein)) return 1;

    reverse_str(dna, buf1, len);
    to_rna(buf1, buf2, len);
    if (translate_rna(buf2, len, protein)) return 1;

    reverse_str(dna, buf1, len);
    complement_str(buf1, buf2, len);
    to_rna(buf2, buf1, len);
    if (translate_rna(buf1, len, protein)) return 1;

    complement_str(dna, buf1, len);
    to_rna(buf1, buf2, len);
    if (translate_rna(buf2, len, protein)) return 1;

    return 0;
}

int main()
{
    char line[MAX_LINE];
    while (fgets(line, sizeof(line), stdin)) {
        int len = (int)strcspn(line, "\r\n");
        line[len] = 0;
        if (len == 1 && line[0] == '*') break;
        char protein[MAX_PROTEIN] = "";
        if (try_translate(line, len, protein))
            printf("%s\n", protein);
        else
            printf("*** No translatable DNA found ***\n");
    }
    return 0;
}