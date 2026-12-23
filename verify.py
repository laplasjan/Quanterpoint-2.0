"""Verify the supplement using just the Python standard library."""
from collections import Counter, defaultdict
from pathlib import Path
import math
import csv
import gzip
import json
import re
import sys
import wave
import hashlib

BASE = Path(__file__).resolve().parent


def check(ok, text):
    if not ok:
        raise ValueError(text)


def read_table(root, table):
    path = root / (table + '.csv')
    opener = open
    if not path.exists() and table == 'trials':
        path = path.with_suffix('.csv.gz')
        opener = gzip.open
    with opener(path, 'rt', encoding='utf-8', newline='') as stream:
        yield from csv.DictReader(stream)


def validate(root):
    # Recalculate the expected risks in a scalar implementation.
    summary = {r['case']:r for r in read_table(root, 'summary')}
    by_level = {(r['case'], float(r['c'])):r for r in read_table(root, 'by_level')}
    banks = defaultdict(list)
    for r in read_table(root, 'conditional_scores'):
        banks[r['case']].append(tuple(float(r[s]) for s in ('s00','s01','s10','s11')))
    check(len(summary)==26 and set(banks)==set(summary), 'Cases or conditional banks missing')
    check(len(by_level)==234, 'Unexpected number of levels')
    for case, values in banks.items():
        check(len(values)==48, 'Missing test context')
        risks=[]
        for i in range(-4,5):
            c=i/4
            p=[(1+c)/4,(1-c)/4,(1-c)/4,(1+c)/4]
            mean=variance=0.
            for scores in values:
                m=sum(z*w for z,w in zip(scores,p))
                mean+=m/48
                variance+=sum(w*(z-m)**2 for z,w in zip(scores,p))/48**2
            check(abs(mean-float(by_level[case,c]['expectation']))<1e-10, 'Mean inconsistency')
            check(abs(math.sqrt(variance)-float(by_level[case,c]['sd']))<1e-8, 'SD inconsistency')
            risks.append((mean-c)**2+variance)
        check(abs(math.sqrt(sum(risks)/9)-float(summary[case]['rmse']))<1e-10,case)
    counts, mc = Counter(), defaultdict(float)
    for r in read_table(root, 'trials'):
        counts[r['case'],r['method'],r['c']]+=1
        check(math.isfinite(float(r['audio'])), 'Invalid audio prediction')
        if r['method']=='matrix':
            mc[r['case']]+=(float(r['audio'])-float(r['c']))**2
    check(len(counts)==26*3*9 and set(counts.values())=={400}, 'Incomplete trial grid')
    for case, val in mc.items():
        check(abs(math.sqrt(val/3600)-float(summary[case]['mc_rmse']))<1e-10, 'MC error')
    echo = list(read_table(root,'reflections'))
    check(len(echo)==222, 'Reflection sweep incomplete')
    for key,case in [('mixed','full'), ('env','env'), ('lag','lag')]:
        v=[r for r in echo if r['probe']==key and float(r['gain'])==.45 and int(r['delay_ms'])==90]
        check(abs(float(v[0]['rmse'])-float(summary[case+'-test-echo']['rmse']))<1e-10,'Echo error')
    if root.resolve()!=(BASE/'results').resolve():
        # Check the article's rounded results even when platform math differs slightly.
        for table, fields in [('summary',['rmse','intercept','slope']),('reflections',['rmse'])]:
            old=list(read_table(BASE/'results',table))
            new=list(read_table(root,table))
            check(len(old)==len(new),table)
            diff=max(abs(float(a[f])-float(b[f])) for a,b in zip(old,new) for f in fields)
            print(f'Reference comparison for {table}, max difference {diff:.3g}')
            check(diff<2e-5, 'Review renderer or environment differences')
    print(f'{len(summary)} exact risks, {sum(counts.values())} estimates and {len(echo)} reflection rows verified.')


def materials():
    tex=(BASE/'paper/manuscript.tex').read_text(encoding='utf-8')
    bib=(BASE/'paper/references.bib').read_text(encoding='utf-8')
    keys=set(re.findall(r'@\w+\{(\w+),',bib))
    check(keys==set(re.findall(r'\\cite\{(\w+)\}',tex)) and len(keys)==11,'Citation mismatch')
    check(tex.count('{')==tex.count('}') and all(s.count('$')%2==0 for s in tex.splitlines()), 'TeX group or math delimiters')
    for name in re.findall(r'\\includegraphics\[.*?\]\{(.*?)\}',tex):
        check((BASE/'paper'/name).is_file(), name)
    for p in (BASE/'examples').glob('*.wav'):
        spec=json.loads(p.with_suffix('.json').read_text(encoding='utf-8'))
        with wave.open(str(p),'rb') as f:
            length=len(spec['rows'])*round(24000*60/spec['bpm'])+72000*spec['concert']
            check(f.getframerate()==24000 and f.getsampwidth()==2 and f.getnframes()==length,p)
        check(p.with_suffix('.mid').read_bytes()[:4]==b'MThd','Missing MIDI')
    print('Manuscript source checks, citation keys, figures and example formats verified.')


if __name__=='__main__':
    validate(Path(sys.argv[1]) if len(sys.argv)>1 else BASE/'results')
    materials()
    manifest=BASE/'SHA256SUMS'
    if manifest.exists():
        for row in manifest.read_text(encoding='utf-8').splitlines():
            digest,name=row.split('  ',1)
            check(hashlib.sha256((BASE/name).read_bytes()).hexdigest()==digest,name)
        print('Distribution checksums verified.')
