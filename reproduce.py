"""Recompute the archive analysis of Study O and finite inquiry benchmarks."""
import csv
import json
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, permutations
from math import comb, factorial, sqrt
from pathlib import Path

import stopping

ROOT = Path(__file__).resolve().parent
MARGINS = dict(W=F(1,100), S=F(1,1000), T=F(1,10000), net=F(8,100))


def average(values):
    return sum(values, F(0)) / len(values)


def descriptive(values):
    mu = average(values)
    se = sqrt(sum((x-mu)**2 for x in values)/(len(values)*(len(values)-1)))
    return {'mean': float(mu), 'descriptive_interval': [float(mu)-2.012*se, float(mu)+2.012*se]}


def inference(k, n):
    def tail(i, p):
        return sum(comb(n,j)*p**j*(1-p)**(n-j) for j in range(i,n+1))

    def invert(i, target):
        lo, hi = 0., 1.
        for _ in range(60):
            mid = (lo+hi)/2
            if tail(i, mid) < target:
                lo = mid
            else:
                hi = mid
        return (lo+hi)/2

    critical = next(i for i in range(n+1) if tail(i,F(1,2)) <= F(1,40))
    return {'one_sided_p': float(tail(k,F(1,2))), 'critical': critical,
            'central_95': [invert(k,.025), invert(k+1,.975)]}


def study(rows):
    summary = {}
    delta = {}
    verdict = {}
    n = len(rows)
    assert n == 48 and [int(row['block']) for row in rows] == list(range(n))
    for rule in ('full', 'restricted'):
        delta[rule] = {}
        metrics = {}
        for m, threshold in MARGINS.items():
            raw = [F(row[rule+'_'+m]) for row in rows]
            cold = [F(row['cold_'+m]) for row in rows]
            gains = [a-b for a,b in zip(raw,cold)]
            delta[rule][m] = gains
            metrics[m] = {**descriptive(gains), 'above_margin': sum(x > threshold for x in gains),
                          'cold_score': float(average(cold)), 'score': float(average(raw))}
        v = [all(delta[rule][m][i] > threshold for m,threshold in MARGINS.items()) for i in range(n)]
        assert v == [int(row[rule+'_pass']) for row in rows]
        assert [metrics[m]['above_margin'] for m in MARGINS] == [48,48,44,48]
        verdict[rule] = v
        summary[rule] = {'metrics': metrics, 'joint_pass': sum(v),
                         'failed_blocks': [i for i,r in enumerate(v) if not r]}
        assert summary[rule]['failed_blocks'] == [13,34,37,46]
    ok = verdict['full']
    assert ok == verdict['restricted']
    summary['joint_test'] = inference(sum(ok), n)
    assert summary['joint_test']['critical'] == 32
    assert [round(x,5) for x in summary['joint_test']['central_95']] == [.80017,.97683]
    assert [round(summary['full']['metrics'][m]['mean'],6) for m in MARGINS] == [
        .026451,.003555,.000356,.175970]
    pairs = list(zip(delta['full']['T'], delta['restricted']['T']))
    diff = [x-y for x,y in pairs]
    assert len({v for p in pairs for v in p}) == 2*n
    assert sum(d>0 for d in diff) == 23 and sum(d<0 for d in diff) == 25
    summary['full_minus_restricted_T'] = {**descriptive(diff),
        'wins': sum(d>0 for d in diff), 'losses': sum(d<0 for d in diff),
        'mean_absolute': float(average(list(map(abs,diff))))}
    assert all(sum(int(row[key]) for key in ('T_won','T_lost','T_tie')) == 192 for row in rows)
    for name, select in [('all', [True]*n), ('passing', ok)]:
        lost = sum(int(r['T_lost']) for r, use in zip(rows,select) if use)
        summary[name+'_parent_losses'] = {'count': lost, 'total': 192*sum(select),
                                         'fraction': lost/(192*sum(select))}
    assert summary['all_parent_losses']['count'] == 3678
    assert summary['passing_parent_losses']['count'] == 3324
    uses = 8*(8+2)*18
    gross = average(delta['full']['net']) + uses*F('0.00001')
    summary['fixed_behavior_pricing'] = {'gross':float(gross), 'break_even':float(gross/uses),
                                         'net_at_0.00015':float(gross-uses*F('0.00015'))}
    return summary, pairs, ok


def win_support(pairs):
    """Count permutations with exactly k wins via rook numbers on nested rows."""
    n = len(pairs)
    x, y = zip(*pairs)
    r = [1] + [0]*n
    for width in sorted(sum(a>b for b in y) for a in x):
        for j in range(n,0,-1):
            r[j] += r[j-1]*max(0,width-j+1)
    counts = [sum((-1)**(j-k)*comb(j,k)*r[j]*factorial(n-j)
                  for j in range(k,n+1)) for k in range(n+1)]
    assert min(counts) >= 0 and sum(counts) == factorial(n)
    possible = {i for i,w in enumerate(counts) if w}
    # Check the support using the empirical CDF differences in S10.
    gap = [sum(a<=t for a in x)-sum(b<=t for b in y) for t in x+y]
    assert possible == set(range(-min(gap),n-max(gap)+1))
    return possible


def matching(pairs, ok):
    x,y = zip(*pairs)
    all_counts = win_support(pairs)
    passed, failed = [win_support([p for p,v in zip(pairs,ok) if v == label]) for label in [True,False]]
    kept = {u+v for u in passed for v in failed}
    assert all_counts == set(range(4,44)) and kept == set(range(4,42))
    assert passed == set(range(4,40)) and failed == set(range(3))
    n = len(ok)
    def wins(a,b):
        return sum(x[i]>y[j] for i,j in zip(a,b))
    def best(group):
        return max(wins(group,p) for p in permutations(group)
                   if all(ok[i]==ok[j] for i,j in zip(group,p)))
    real = wins(range(n),range(n))
    assert max(real-wins(g,g)+best(g) for g in combinations(range(n),2)) == 24
    hist = Counter()
    reversals = []
    for g in combinations(range(n),3):
        before, after = wins(g,g),best(g)
        if real+after-before > n//2:
            hist[before,after] += 1
            reversals.append((*g, before, after))
    assert hist == {(0,2):932,(1,3):4}
    g,h = (0,4,6), (4,6,0)
    assert all(ok[i] for i in g) and wins(g,g)==0 and wins(g,h)==2
    return {'no_links': sorted(all_counts), 'with_verdicts': sorted(kept),
            'observed': real, 'triples': comb(n,3), 'reversals': len(reversals),
            'zero_to_two': hist[0,2], 'one_to_three': hist[1,3],
            'example_micro_units': [[i,float(x[i]*10**6),float(y[i]*10**6),j,float(y[j]*10**6)]
                                    for i,j in zip(g,h)]}, reversals


def stab(pairs, digits=None):
    def rounded(x):
        return x if digits is None else round(x,digits)
    span = [(*sorted(map(rounded,p)),i) for i,p in enumerate(pairs)]
    pending = [s for s in span if s[0]<s[1]]
    tied = len(span)-len(pending)
    ids = []
    while pending:
        _, high, i = min(pending, key=lambda s:s[1])
        cut = max(a for a,_,_ in pending if a < high)
        ids.append(i)
        pending = [(a,b,j) for a,b,j in pending if not a <= cut < b]
    return ids, tied


def ordered(pairs):
    """Optimize contiguous rank bins by DP; objective is correct assignments."""
    scores = sorted((v,i,label) for i,p in enumerate(pairs) for label,v in enumerate(p))
    n = len(scores)
    answer = {}
    for known in (True,False):
        weight = [[0]*(n+1) for _ in range(n)]
        for i in range(n):
            blocks = set()
            labels = [0,0]
            for j in range(i,n):
                _,index,label = scores[j]
                labels[label] += 1
                blocks.add(index)
                weight[i][j+1] = len(blocks) if known else max(labels)
        current = [0]+[-n-1]*n
        curve = []
        for k in range(1,n+1):
            current = [-n-1]*k + [max(current[i]+weight[i][j] for i in range(k-1,j))
                                    for j in range(k,n+1)]
            curve.append(current[n])
            if current[n] == n:
                break
        if known:
            ends = [0,1,4,6,11,19,25,28,31,35,42,47,54,62,69,76,83,89,93,95,96]
            assert sum(weight[a][b] for a,b in zip(ends,ends[1:])) == n
        answer['known' if known else 'hidden'] = curve
    witness, tied = stab(pairs)
    assert not tied and witness == [13,46,34,20,45,47,42,0,39,2,1,33,26,8,43,44,12,22,6]
    assert len(answer['known']) == len(witness)+1 == 20
    assert len(answer['hidden']) == 1+sum(s[2]!=z[2] for s,z in zip(scores,scores[1:])) == 56
    assert answer['known'][:2] == [48,56] and answer['hidden'][:2] == [48,53]
    assert sum((x>F('.000435'))!=(y>F('.000435')) for x,y in pairs) == 8
    answer['disjoint_witness'] = witness
    for d in (5,6):
        ids, tied = stab(pairs,d)
        assert (len(ids),tied) == ((21,2) if d==5 else (19,0))
        answer['round_'+str(d)] = {'cuts':len(ids), 'ties':tied}
    return answer


def main():
    if not __debug__:
        raise RuntimeError('Run Python without -O so that all checks are active.')
    with (ROOT/'data/study_o.csv').open(encoding='ascii',newline='') as f:
        rows = list(csv.DictReader(f))
    results, pairs, ok = study(rows)
    support, triples = matching(pairs,ok)
    out = {'study_o': results, 'matching': support, 'ordered': ordered(pairs),
           'inquiry': stopping.evaluate()}
    target = ROOT/'results'
    target.mkdir(exist_ok=True)
    (target/'summary.json').write_text(json.dumps(out, sort_keys=True, indent=2)+'\n', encoding='ascii')
    with (target/'reversals.csv').open('w', newline='', encoding='ascii') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['block_a','block_b','block_c','observed_wins_in_triple','maximum_wins_in_triple'])
        writer.writerows(triples)
    print('Study O: %d/48 joint passes, %d paired wins.' % (results['full']['joint_pass'],support['observed']))
    print('Missing links: %d to %d wins with verdicts, %d/%d triples allow reversal.' %
          (min(support['with_verdicts']),max(support['with_verdicts']),support['reversals'],support['triples']))
    print('Smallest error-free partitions:',len(out['ordered']['known']),len(out['ordered']['hidden']))
    print('First profitable horizons:',*[out['inquiry'][k]['first'] for k in ('complete','selective','adaptive')])
    print('All checks passed. Outputs are in results/.')


if __name__ == '__main__':
    main()

