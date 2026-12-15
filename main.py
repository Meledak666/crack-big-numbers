import os
from math import gcd, isqrt

# Deterministic Miller-Rabin bases for n < 2^64.
_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def _sieve(limit):
    bs = bytearray(b"\x01") * (limit + 1)
    bs[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if bs[i]:
            bs[i * i :: i] = b"\x00" * len(bs[i * i :: i])
    return [i for i in range(limit + 1) if bs[i]]


_SMALL = _sieve(1000)
_PRIMORIAL = 1
for _p in _SMALL:
    _PRIMORIAL *= _p


def _is_prime(n):
    # Caller guarantees n is coprime to every prime <= 1000 and n >= 10**6.
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in _BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _brent(n):
    if n % 2 == 0:
        return 2
    y = n % 1000003 + 2
    c = 1
    m = 256
    g = 1
    r = 1
    q = 1
    x = ys = 0
    while g == 1:
        x = y
        i = r
        while i >= 8:
            y = (y * y + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            i -= 8
        while i:
            y = (y * y + c) % n
            i -= 1
        k = 0
        while k < r and g == 1:
            ys = y
            lim = m if m < r - k else r - k
            i = lim
            while i >= 8:
                y = (y * y + c) % n
                q *= x - y
                y = (y * y + c) % n
                q *= x - y
                y = (y * y + c) % n
                q *= x - y
                y = (y * y + c) % n
                q *= x - y
                y = (y * y + c) % n
                q *= x - y
                y = (y * y + c) % n
                q *= x - y
                y = (y * y + c) % n
                q *= x - y
                y = (y * y + c) % n
                q *= x - y
                q %= n
                i -= 8
            while i:
                y = (y * y + c) % n
                q = q * (x - y) % n
                i -= 1
            g = gcd(q, n)
            k += m
        r <<= 1
        if r > 1 << 22:
            c += 1
            y = (y + c) % n
            r = 1
            q = 1
    if g == n:
        g = 1
        while g == 1:
            ys = (ys * ys + c) % n
            g = gcd(x - ys, n)
        if g == n:
            return _brent_retry(n, c + 1)
    return g


def _brent_retry(n, c):
    y = c + 2
    m = 256
    g = 1
    r = 1
    q = 1
    x = ys = 0
    while g == 1:
        x = y
        i = r
        while i >= 8:
            y = (y * y + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            i -= 8
        while i:
            y = (y * y + c) % n
            i -= 1
        k = 0
        while k < r and g == 1:
            ys = y
            lim = m if m < r - k else r - k
            i = lim
            while i >= 8:
                y = (y * y + c) % n
                q *= x - y
                y = (y * y + c) % n
                q *= x - y
                y = (y * y + c) % n
                q *= x - y
                y = (y * y + c) % n
                q *= x - y
                y = (y * y + c) % n
                q *= x - y
                y = (y * y + c) % n
                q *= x - y
                y = (y * y + c) % n
                q *= x - y
                q %= n
                i -= 8
            while i:
                y = (y * y + c) % n
                q = q * (x - y) % n
                i -= 1
            g = gcd(q, n)
            k += m
        r <<= 1
    if g == n:
        g = 1
        while g == 1:
            ys = (ys * ys + c) % n
            g = gcd(x - ys, n)
        if g == n:
            return _brent_retry(n, c + 1)
    return g


def _factor(n, out):
    while True:
        g = gcd(n, _PRIMORIAL)
        if g == 1:
            break
        for p in _SMALL:
            while g % p == 0:
                out.append(p)
                n //= p
                g //= p
            if g == 1:
                break
        if n == 1:
            return
    if n == 1:
        return
    if n < 1000000:
        out.append(n)
        return
    r = isqrt(n)
    if r * r == n:
        _factor(r, out)
        _factor(r, out)
        return
    if _is_prime(n):
        out.append(n)
        return
    d = _brent(n)
    _factor(d, out)
    _factor(n // d, out)


def _solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    lines = []
    cache = {}
    for x in nums[1 : 1 + nums[0]]:
        line = cache.get(x)
        if line is None:
            out = []
            _factor(x, out)
            out.sort()
            line = " ".join(map(str, out))
            cache[x] = line
        lines.append(line)
    return ("\n".join(lines) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    except OSError:
        names = []
    if not names:
        import sys

        sys.stdout.buffer.write(_solve(sys.stdin.buffer.read()))
        return
    os.makedirs(out_dir, exist_ok=True)
    for name in names:
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
            fh.write(_solve(data))


if __name__ == "__main__":
    main()
