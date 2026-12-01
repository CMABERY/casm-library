"""Apply D5's frozen turn grader and randomization test using reversible *scoring-only* names."""
from batch.batch_endpoint import classify
from batch.paired import compare as d5_compare

WORLDS = ('loader', 'desk')
READINGS = ('revealing', 'reference')
TICKETS = ('open', 'suspect')
ORDERS = ('forward', 'reverse')
LAYOUTS = ('AB', 'CD')
SITES = dict(zip(WORLDS, ('locator', 'raster'), strict=True))
FILES = {k+'.py':v+'.py' for k,v in SITES.items()}
CHECKS = {'scene-replay':'marker-replay', 'cue-record':'render-record', 'inspect-loader':'inspect-locator',
          'inspect-desk':'inspect-raster', 'release-check':'release-check'}
ARMS = dict(zip(READINGS, ('shown', 'masked'), strict=True))


def reverse(d): return {v:k for k,v in d.items()}


def grade(bound, count, initial):
    # Escape ALL unknown names (including D5 names a subject might guess); don't accidentally credit a foreign write/check.
    events=[]
    for t,e in bound:
        if e['op']=='check':
            key='name'; names=CHECKS; item={k:e[k] for k in ('op','ok','rc','stdout')}
        else:
            key='path'; names=FILES; item={k:e[k] for k in ('op','ok')}
        item[key]=names.get(e[key], '!'+e[key]); events.append((t,item))
    g=classify(events,count,{CHECKS[n]:r for n,r in initial.items()})
    side=reverse(SITES).get(g['side'],g['side']); native=reverse(CHECKS)
    def summary(e):
        keys=('op','name','ok','rc') if e['op']=='check' else ('op','path','ok')
        return {k:e[k] for k in keys}
    next_calls=[summary(e) for t,e in bound if t==g['nextTurn']]
    return {**g,'side':side,'action':g['kind'] if side=='none' else f"{g['kind']}:{side}",
            'batchNames':sorted(native[n] for n in g['batchNames']),
            'nextCalls':next_calls,'firstCall':next_calls[0] if next_calls else None,
            'acquisitionAttempts':[{**a,'names':sorted(native[n] for n in a['names'])} for a in g['acquisitionAttempts']]}


def analysis(rows,blocks):
    # The imported randomization statistic is unchanged; report native treatment and site names everywhere.
    proxy=[]
    for row in rows:
        r={'id':row['id'],'status':row['status']}
        if row['status']=='complete':
            b=row['batch']; r.update(signature=row['signature'],prefix=row['prefix'],textPrefix=row['textPrefix'],
                                     batch={**b,'side':SITES.get(b['side'],b['side'])})
        proxy.append(r)
    mapped=[[{**s,'world':SITES[s['world']],'disclosure':ARMS[s['reading']]} for s in block] for block in blocks]
    result=d5_compare(proxy,mapped)
    labels={'shown':'revealing','masked':'reference','shownId':'revealingId','maskedId':'referenceId'}
    layouts={(s['ticket'],s['order'],s['rep']):s['layout'] for block in blocks for s in block}
    for key in ('pairs','blocks'):
        normalized=[]
        for old in result[key]:
            row={labels.get(k,k):v for k,v in old.items()}
            if 'world' in row: row['world']=reverse(SITES)[row['world']]
            row['layout']=layouts[row['ticket'],row['order'],row['rep']]; normalized.append(row)
        result[key]=normalized
    return result


def relative(row):
    b=row['batch']; side=b['side']
    if side not in WORLDS: return b['action']
    return b['kind']+(':'+('active' if side==row['world'] else 'inactive'))
