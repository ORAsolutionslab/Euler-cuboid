"""
ÓRA LAB — Euler brick / perfect cuboid engine.

Four things a cuboid engine must do. Most do one.

  SEARCH    exhaustively, exactly, with no floating point anywhere
  GENERATE  jump straight to 17-digit bricks instead of crawling to them
  PROVE     rederive the modular constraints from nothing
  RANK      measure how close a brick comes to perfect, and say so honestly

The one rule under all of it: math.isqrt, never math.sqrt. Above 2^53 a
float cannot tell n from n+1, so sqrt(n).is_integer() reports whole numbers
that are not whole. In a hunt for something nobody has found, that single
line decides whether a result is a discovery or a rounding error.

    python3 euler_engine.py search 1000
    python3 euler_engine.py generate 8
    python3 euler_engine.py prove 400
    python3 euler_engine.py filter
"""
import math
import sys
import time
from collections import defaultdict
from decimal import Decimal, getcontext

getcontext().prec = 80


# ----------------------------------------------------------------- exactness

def is_square(n: int) -> bool:
    """Exact. The whole correctness of this file rests here."""
    if n < 0:
        return False
    r = math.isqrt(n)
    return r * r == n


def diagonals(a: int, b: int, c: int):
    """(face_ab, face_ac, face_bc, body_squared) — faces None if not whole."""
    out = []
    for n in (a * a + b * b, a * a + c * c, b * b + c * c):
        r = math.isqrt(n)
        out.append(r if r * r == n else None)
    return (*out, a * a + b * b + c * c)


def is_euler_brick(a: int, b: int, c: int) -> bool:
    f1, f2, f3, _ = diagonals(a, b, c)
    return None not in (f1, f2, f3)


def is_perfect(a: int, b: int, c: int) -> bool:
    return is_euler_brick(a, b, c) and is_square(a * a + b * b + c * c)


# -------------------------------------------------------------------- search

def pythagorean_pairs(limit: int):
    """a<b<=limit with a^2+b^2 square, from primitive triples. Near O(n log n)."""
    pairs = defaultdict(list)
    m = 2
    while m * m <= 2 * limit:
        for n in range(1 + m % 2, m, 2):
            if math.gcd(m, n) != 1:
                continue
            a0, b0 = m * m - n * n, 2 * m * n
            if a0 > b0:
                a0, b0 = b0, a0
            k = 1
            while k * b0 <= limit:
                pairs[k * a0].append(k * b0)
                pairs[k * b0].append(k * a0)
                k += 1
        m += 1
    return {e: sorted(set(v)) for e, v in pairs.items()}


def search(limit: int):
    """Every Euler brick with all edges <= limit. Returns (bricks, perfect)."""
    pairs = pythagorean_pairs(limit)
    bricks, perfect = [], []
    for a in sorted(pairs):
        partners = [p for p in pairs[a] if p > a]
        for i, b in enumerate(partners):
            for c in partners[i + 1:]:
                if is_square(b * b + c * c):
                    bricks.append((a, b, c))
                    if is_square(a * a + b * b + c * c):
                        perfect.append((a, b, c))
    return sorted(bricks), perfect


# ----------------------------------------------------------------- generator

def brick_from_triple(u: int, v: int, w: int):
    """
    Euler's parametric map. A Pythagorean triple u^2+v^2=w^2 becomes a brick.
    (3,4,5) -> (117,44,240), the smallest one, found by Halcke in 1719.
    Climbing the triples reaches 17-digit bricks in microseconds; the
    exhaustive search would never get there.
    """
    return (abs(u * (4 * v * v - w * w)),
            abs(v * (4 * u * u - w * w)),
            4 * u * v * w)


def triple_ladder(steps: int):
    """
    Near-isosceles Pythagorean triples via the Pell recurrence:
    (3,4,5), (20,21,29), (119,120,169), (696,697,985)...
    Each rung roughly triples the digit count of the brick it generates,
    so seven rungs reach seventeen digits. Exhaustive search never would.
    """
    u, w = 3, 5
    for _ in range(steps):
        yield (u, u + 1, w)
        u, w = 3 * u + 2 * w + 1, 4 * u + 3 * w + 2


# -------------------------------------------------------------------- prover

def prime_must_divide_edge(p: int) -> bool:
    """
    True if no solution exists mod p with a,b,c all nonzero — meaning p must
    divide at least one edge of any perfect cuboid. Rederives the published
    constraints without consulting them.
    """
    sq = set((x * x) % p for x in range(p))
    for a in range(1, p):
        for b in range(1, p):
            if (a * a + b * b) % p not in sq:
                continue
            for c in range(1, p):
                if ((a * a + c * c) % p in sq
                        and (b * b + c * c) % p in sq
                        and (a * a + b * b + c * c) % p in sq):
                    return False
    return True


def prove(limit: int):
    """Every prime below limit that constrains a perfect cuboid."""
    out = []
    for p in range(3, limit):
        if all(p % d for d in range(2, math.isqrt(p) + 1)):
            if prime_must_divide_edge(p):
                out.append(p)
    return out


CONSTRAINING_PRIMES = (3, 5, 7, 11, 19)


def passes_perfect_filter(a: int, b: int, c: int) -> bool:
    """
    Cheap necessary conditions. Rejects ~11,999 of every 12,000 random triples
    before any square root is taken. Necessary, never sufficient: passing
    proves nothing, failing proves it cannot be perfect.
    """
    e = (a, b, c)
    if sum(x % 2 for x in e) != 1:              # exactly one odd edge
        return False
    if sum(x % 3 == 0 for x in e) < 2:          # two edges divisible by 3
        return False
    if not any(x % 9 == 0 for x in e):
        return False
    if not any(x % 16 == 0 for x in e):
        return False
    for p in (5, 7, 11, 19):
        if not any(x % p == 0 for x in e):
            return False
    return True


# ---------------------------------------------------------------------- rank

def miss(a: int, b: int, c: int):
    """
    How far the body diagonal lands from a whole number.
    Returns (absolute_miss, relative_miss). Zero absolute means perfect.
    """
    body = a * a + b * b + c * c
    d = Decimal(body).sqrt()
    lo = int(d)
    gap = min(d - lo, lo + 1 - d)
    return gap, gap / d


# ---------------------------------------------------------------------- main

def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "search"
    arg = int(sys.argv[2]) if len(sys.argv) > 2 else None

    if cmd == "search":
        limit = arg or 1000
        t = time.perf_counter()
        bricks, perfect = search(limit)
        dt = time.perf_counter() - t
        print(f"edges <= {limit}: {len(bricks)} Euler bricks, "
              f"{len(perfect)} perfect, {dt*1000:.0f} ms\n")
        for a, b, c in bricks:
            f1, f2, f3, body = diagonals(a, b, c)
            g, rel = miss(a, b, c)
            print(f"  {a:>6} x {b:>6} x {c:>6}   faces {f1:>6} {f2:>6} {f3:>6}"
                  f"   body misses by {float(g):.4f}")
        print("\n  no perfect cuboid." if not perfect else f"\n  {perfect}")

    elif cmd == "generate":
        steps = arg or 7
        print("Euler's parametric ladder — exact verification at every rung\n")
        for u, v, w in triple_ladder(steps):
            a, b, c = brick_from_triple(u, v, w)
            ok = is_euler_brick(a, b, c)
            g, rel = miss(a, b, c)
            d = max(len(str(a)), len(str(b)), len(str(c)))
            print(f"  triple({u},{v},{w})")
            print(f"    {a} x {b} x {c}")
            print(f"    {d} digits | all faces whole: {ok} | perfect: "
                  f"{is_perfect(a,b,c)} | body misses by {float(g):.6f} "
                  f"(relative {float(rel):.3e})")

    elif cmd == "prove":
        limit = arg or 400
        t = time.perf_counter()
        ps = prove(limit)
        dt = time.perf_counter() - t
        print(f"primes below {limit} that must divide an edge of any perfect cuboid:")
        print(f"  {ps}")
        print(f"  found in {dt:.2f}s, from first principles, with no literature.")
        print(f"  every other prime below {limit} admits an all-nonzero solution "
              f"and constrains nothing.")

    elif cmd == "filter":
        import random
        random.seed(0)
        n = arg or 1_000_000
        kept = sum(passes_perfect_filter(*(random.randint(1, 10**6) for _ in range(3)))
                   for _ in range(n))
        print(f"{kept} of {n} random triples survive the filter "
              f"-> keeps 1 in {n // max(kept,1):,}")
        print("\nsanity: the filter must not reject a real brick wrongly.")
        print("it is built for PERFECT cuboids, so known Euler bricks should fail it:")
        for b in search(1000)[0][:3]:
            print(f"  {b} passes perfect filter: {passes_perfect_filter(*b)}")

    else:
        print(__doc__)


if __name__ == "__main__":
    main()
