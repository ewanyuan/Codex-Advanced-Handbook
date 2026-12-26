/* Original, deliberately small teaching program. No external access. */
#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <string.h>

#if defined(_WIN32)
__declspec(dllexport)
#endif
#if defined(__GNUC__)
__attribute__((noinline))
#endif
long long net_amount(long long gross, long long refund) {
    return gross - refund;
}
static int parse_amount(const char *s, long long *out) {
    char *end;
    if (!s[0]) return 0;
    for (const char *p = s; *p; p++) if (*p < '0' || *p > '9') return 0;
    errno = 0; long long n = strtoll(s, &end, 10);
    if (errno || *end || n < 0 || n > 1000000000LL) return 0;
    *out = n; return 1;
}
int main(int argc, char **argv) {
    long long gross, refund;
    if (argc != 3 || !parse_amount(argv[1], &gross) || !parse_amount(argv[2], &refund)) {
        fprintf(stderr, "usage: net_amount GROSS REFUND (0..1000000000 integer cents)\n");
        return 2;
    }
    printf("%lld\n", net_amount(gross, refund));
    return 0;
}
