"""
Why this repository exists.

Nearly every amateur perfect-cuboid searcher tests whether a number is a
perfect square like this:

    math.sqrt(n).is_integer()

Above 2**53 a float cannot tell n from n+1. The square root lands exactly on
an integer and the test says yes. It is not a rare edge case. In the range
where a serious cuboid search actually runs, it is the normal case.

Run this file. It takes a second.
"""
import math

def float_test(n):      # what most code does
    return math.sqrt(n).is_integer()

def exact_test(n):      # what it should do
    r = math.isqrt(n)
    return r * r == n


def main():
    print("A single example first\n")
    n = 10**16 + 1
    print(f"  n = {n}")
    print(f"    math.sqrt(n).is_integer() -> {float_test(n)}")
    print(f"    isqrt(n)**2 == n          -> {exact_test(n)}")
    print(f"    isqrt(n) = {math.isqrt(n)},  squared = {math.isqrt(n)**2}")
    print(f"    off by {n - math.isqrt(n)**2}\n")

    print("Now a sweep, in the range a real cuboid search lives in\n")
    for base, label in ((10**4, "n ~ 10^8 "),
                        (10**6, "n ~ 10^12"),
                        (10**8, "n ~ 10^16")):
        wrong = 0
        total = 4000
        for k in range(base, base + total):
            m = k * k + 1                       # never a perfect square
            if float_test(m) and not exact_test(m):
                wrong += 1
        pct = 100 * wrong / total
        print(f"  {label}: {wrong:>5} of {total} non-squares called square "
              f"by the float test  ({pct:.1f}%)")

    print("\n  At 10^16 the float test is wrong every single time.")
    print("  A cuboid search using it will eventually print a perfect cuboid")
    print("  that is not one, and the person running it will believe it.\n")
    print("  math.isqrt is exact, integer-only, and no slower in practice.")


if __name__ == "__main__":
    main()
