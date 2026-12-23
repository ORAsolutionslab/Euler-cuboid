# euler-cuboid

Exact, fast tools for Euler bricks and the perfect cuboid problem.

A **Euler brick** has integer edges and integer face diagonals. A **perfect
cuboid** also has an integer space diagonal. None has ever been found; none has
been proved impossible. Open since 1719.

---

## Why this exists

Most amateur cuboid searchers test for a perfect square like this:

```python
math.sqrt(n).is_integer()
```

Above 2<sup>53</sup> a float cannot tell `n` from `n+1`. The square root lands
exactly on an integer and the test returns `True` for a number that is not a
square.

Run `float_bug.py`:

```
n ~ 10^8 :     0 of 4000 non-squares called square by the float test  (0.0%)
n ~ 10^12:     0 of 4000 non-squares called square by the float test  (0.0%)
n ~ 10^16:  4000 of 4000 non-squares called square by the float test  (100.0%)
```

At 10<sup>16</sup> — the range a serious search actually runs in — the float
test is wrong **every single time**. A search using it will eventually print a
perfect cuboid that is not one, and whoever is running it will believe it.

The fix is one line:

```python
r = math.isqrt(n); r * r == n
```

Exact, integer-only, available since Python 3.8, and no slower in practice.
Every test in this repository uses it.

---

## Usage

```bash
python3 euler_engine.py search 1000      # exhaustive search
python3 euler_engine.py generate 7       # climb to 17-digit bricks
python3 euler_engine.py prove 400        # rederive the modular constraints
python3 euler_engine.py filter           # how hard the constraints prune
```

### search

Every Euler brick with all edges below a limit. Indexes Pythagorean pairs from
primitive triples and extends them, instead of walking every triple.

```
edges <= 1000: 10 Euler bricks, 0 perfect cuboids, 3 ms
```

### generate

Euler's parametric map turns a Pythagorean triple into a brick. Climbing the
near-isosceles triples via the Pell recurrence reaches **17-digit edges in
microseconds**, where exhaustive search would never arrive.

```
triple(137903,137904,195025)
  5245182284664817 x 5245068180412944 x 14835454480891200
  17 digits | all faces whole: True | perfect: False | body misses by 0.152437
```

The relative miss collapses from 1.47e-03 to 9.19e-18 as the bricks grow. The
absolute miss does not move — it wanders between 0.15 and 0.41 with no sign of
heading for zero.

### prove

For each prime *p*, asks whether the cuboid system has any solution mod *p*
with all three edges nonzero. If none exists, *p* must divide an edge of any
perfect cuboid. Run over the primes below 400 it returns:

```
[3, 5, 7, 11, 19]
```

That is the complete published list, rederived from first principles with no
literature consulted, in a few seconds. **Every other prime below 400 admits an
all-nonzero solution and constrains nothing.**

`modtest2.c` is the same proof in 40 lines of C if you want it instantly.

### filter

The combined necessary conditions keep roughly **1 triple in 12,000**.
Necessary, never sufficient: failing proves a triple cannot be perfect, passing
proves nothing.

---

## What this does not claim

Nothing here is a discovery.

- `math.isqrt` has been in the standard library since Python 3.8, and the
  failure of floats above 2<sup>53</sup> is textbook.
- The modular constraints are Kraitchik's. This code rederives them; it did
  not find them.
- The parametric generator is Euler's.
- No perfect cuboid is found, and no proof of impossibility is offered.

What is offered is a searcher that **cannot report a false positive**, and
which reaches 17-digit bricks instantly. If you are hunting this problem, start
from something that will not lie to you.

A note on cryptography, since it comes up: an unsolved problem is not a cipher.
Useful cryptography needs average-case hardness and a trapdoor. The cuboid is
hard to find and trivial to check — a beautiful lock with no key.

---

## License

MIT. Do what you like with it.
