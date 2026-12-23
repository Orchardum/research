"""Numerical certificates for the finite model in Appendix S28. No fitted inputs."""
from fractions import Fraction as F
from itertools import product


def masses(z, flip):
    """Joint numerators for the six signs, in units of 1/2048."""
    return sum((4 + z[i]*z[2]) * (4 + z[3+(i ^ flip)]*z[5]) for i in (0, 1))


def certificate():
    outcomes = {z: (masses(z, 0), masses(z, 1)) for z in product((-1, 1), repeat=6)}
    for law in (0, 1):
        ratios = (F(15, 17), F(1), F(17, 15))
        bins = [sum(m[law] for m in outcomes.values() if F(*m) == r) for r in ratios]
        assert bins == ([240, 1536, 272] if law == 0 else [272, 1536, 240])
        # Read both votes, then the next votes, then both labels if needed.
        fees = {2: 0, 4: 0, 6: 0}
        for z, m in outcomes.items():
            cost = 2 if z[0] == z[1] else 4 if z[3] == z[4] else 6
            fees[cost] += m[law]
            assert (cost < 6) == (m[0] == m[1])
        assert list(fees.values()) == [1024, 512, 512]
    totals = {}
    for x in product((-1, 0, 1), repeat=6):
        leaves = [m for z, m in outcomes.items() if all(a in (0, b) for a, b in zip(x, z))]
        u, v = totals[x] = tuple(map(sum, zip(*leaves)))
        if u != v:
            assert all((a-b)*(u-v) >= 0 for a, b in leaves)
            assert 16*abs(u-v) == sum(a+b for a, b in leaves if a != b)
    root = (0,)*6
    assert len(totals) == 729 and totals[root] == (2048, 2048)
    for law in (0, 1):
        value = {}
        for x in sorted(totals, key=lambda a: a.count(0)):
            u, v = totals[x]
            read = [sum(value[x[:j]+(s,)+x[j+1:]] for s in (-1, 1))-totals[x][law]
                    for j, item in enumerate(x) if item == 0]
            value[x] = max([112*abs(u-v)] + read)
        assert value[root] == 0 and read == [0, 0, -896, 0, 0, -896]
    return {'partial_assignments': len(totals), 'root_continuations': [str(F(v, 2048)) for v in read]}


def adaptive(t):
    # The k=0 option is abstention. Break ties in favor of fewer reads.
    values = []
    for k in range(t//28 + 1):
        m = F(17**k - 15**k, 17**k + 15**k)
        cost = 224*k*m
        values.append(((t*max(0, 8*m-2) - cost)/4096, -k, cost))
    surplus, neg_k, cost = max(values)
    return {'horizon': t, 'threshold': -neg_k, 'net_exact': str(surplus),
            'net': float(surplus), 'expected_reads': float(cost)}


def fixed():
    # Polynomial coefficients in ascending order. The exact integer loop
    # checks the sign of every surplus before any decimal conversion.
    poly = [1]
    gains = {}
    for n in range(1, 1050):
        nxt = [0]*(len(poly)+2)
        for i, x in enumerate(poly):
            nxt[i] += 15*x
            nxt[i+1] += 96*x
            nxt[i+2] += 17*x
        poly = nxt
        d = 128**n
        a = sum(max(0, 4*abs(x-y)-x-y) for x, y in zip(poly, reversed(poly)))
        assert sum(poly) == d and 0 <= a <= 6*d
        gains[n] = (a, d)
    results = {}
    for method, fee in [('complete', F(6)), ('selective', F(7, 2))]:
        horizon, length = min((fee*n*d/a, n) for n, (a,d) in gains.items() if a)
        first = horizon.numerator//horizon.denominator + 1
        viable = [n for n, (a,d) in gains.items() if first*a > fee*n*d]
        assert 1050*fee > first*6  # Larger batches cannot cross earlier.
        assert viable == list(range(viable[0], viable[-1]+1))
        a, d = gains[160]
        results[method] = {'first': first, 'minimum_ratio': float(horizon),
                           'best_batch': length, 'positive_n_at_first': [viable[0], viable[-1]],
                           'net_T800_n160': float((800*F(a,d)-160*fee)/4096)}
    assert results['complete']['positive_n_at_first'] == [159, 163]
    assert results['selective']['positive_n_at_first'] == [150, 174]
    assert results['selective']['best_batch'] == results['complete']['best_batch'] == 161
    return results


def evaluate():
    answer = {'certificate': certificate(), **fixed()}
    # The objective is nondecreasing in service count. Find the first
    # strictly profitable horizon without inserting the published answer.
    a, b = 0, answer['selective']['first']
    while b-a > 1:
        mid = (a+b)//2
        if F(adaptive(mid)['net_exact']) > 0:
            b = mid
        else:
            a = mid
    answer['adaptive'] = {'first': b, 'at_first': adaptive(b), 'before': adaptive(a),
                          'at_800': adaptive(800)}
    assert [answer[k]['first'] for k in ('complete','selective','adaptive')] == [1048, 612, 488]
    assert adaptive(b)['threshold'] == 8
    assert F(adaptive(b)['net_exact']) == F(320443843, 1220946952448)
    assert F(adaptive(a)['net_exact']) == 0
    return answer

