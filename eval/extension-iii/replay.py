"""Reconstruct each fresh workspace from its card and rerun every recorded receipt. No model calls."""
from pathlib import Path
import sys
import tempfile

from broker import check, dispatch, sha
from pilot import CAL, TOOLS, arms, cases, fingerprint, load, lock_fields, prompt, start_signature


def replay(root):
    lib,seals=arms(); cards=cases(); freeze=load(root/'freeze.json'); assert lock_fields()==freeze['files'] and seals==load(root/'arms.json')
    assert all(fingerprint(v)==freeze['cards'][k]['sha256'] for k,v in cards.items())
    paths=sorted((root/'calibration').glob('*.json'))+sorted((root/'runs').glob('*.json')); events=checks=0; groups={}
    for p in paths:
        r=load(p); card=CAL if r['fixture']=='calibration' else cards[r['fixture']]; catalog=lib[r['arm']]
        assert sha(prompt(card).encode())==r['promptSha256'] and fingerprint(card['files'])==r['initialSha256']
        if r['status']=='complete':
            ts=[s for s in r['surface'] if s['event']=='transport']; assert ts and len(ts)==len(r['turns']) and all(s['ok'] and s['tools']==TOOLS and s['effort']=='low' and s['model']=='claude-haiku-5-5' and not s['foreign'] and s['hasRouter'] for s in ts)
            groups.setdefault((r['fixture'],r['rep']),[]).append(start_signature(r))
        with tempfile.TemporaryDirectory() as tmp:
            w=Path(tmp)
            for k,v in card['files'].items(): f=w/k; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(v)
            for e in r['actions']:
                args={k:e[k] for k in ('name','path','content') if k in e}; observed=dispatch(w,catalog,card['checks'],e['op'],args); logged={k:v for k,v in observed.items() if k!='text' or not observed['ok']}; assert logged==e,(p.stem,e.get('path') or e.get('name'),logged,e); events+=1; checks+=e['op']=='check'
            assert r['after']=={str(f.relative_to(w)):f.read_text() for f in w.rglob('*') if f.is_file()}
            for name,receipt in r['post'].items(): assert check(w,card['checks'][name])==receipt,(p.stem,name);checks+=1
    matched=sum(len(g)==2 and g[0]==g[1] for g in groups.values()); print(f'{len(paths)} trial traces replayed, {events} broker events, {checks} check/terminal receipts, {matched} complete matched pairs including calibration.')


if __name__=='__main__':replay(Path(sys.argv[1]))
