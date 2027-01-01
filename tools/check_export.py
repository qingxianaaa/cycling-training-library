"""Offline regression checks of individual, weekly and complete downloads."""
from pathlib import Path
import json
import tempfile
import zipfile
from export import ROOT, export
from verify import fit_steps, merge

def check():
    catalog=json.loads((ROOT/'courses/archive.json').read_text())['plans']
    catalog+=json.loads((ROOT/'catalog.json').read_text())['plans']
    with tempfile.TemporaryDirectory() as folder:
        path=Path(folder)/'selection.zip'
        for pid,week,day in [('plan-32',7,2),('block-b02',1,2),('block-p01',3,None),('block-p04',None,None),
                             ('pro-ronnestad-v2',7,2),('pro-sola-v2',None,None)]:
            item=next(c for c in catalog if c['id']==pid)
            p=json.loads((ROOT/item['data']).read_text())
            export(p,path,week,day,ftp=280)
            with zipfile.ZipFile(path) as z:
                expected=1
                for w in p['weeks']:
                    if week and week!=w['week']:
                        continue
                    for d in w['days']:
                        if not d['seconds'] or day and day!=d['day']:
                            continue
                        key=f"W{w['week']:02d}/GY-{pid}-W{w['week']:02d}-D{d['day']}"
                        steps=[(s['seconds'],s['ftpPercent']) for slot in d['slots'] for s in slot['steps']]
                        assert fit_steps(z.read('FIT/'+key+'.fit'))[0]==merge(steps)
                        lines=z.read('ERG/'+key+'.erg').decode().split('[COURSE DATA]')[1].strip().splitlines()[:-1]
                        assert len(lines)==len(steps)*2
                        elapsed=0
                        for i,(duration,power) in enumerate(steps):
                            for a in (0,1):
                                time,watts=lines[2*i+a].split()
                                assert int(watts)==round(power*280/100)
                                assert round(float(time)*60)==elapsed+a*duration
                            elapsed+=duration
                        expected+=6
                assert len(z.namelist())==expected
        print('PASS: individual / week / plan and ERG')
        def session(pid):
            info=next(c for c in catalog if c['id']==pid)
            days=json.loads((ROOT/info['data']).read_text())['weeks'][2]['days']
            return next(d['slots'][0]['steps'] for d in days if d['kind']=='focus')
        u=session('block-p01')
        assert sum(t['seconds']==40 and t['ftpPercent']==115 for t in u)==24
        assert sum(t['seconds']==20 and t['ftpPercent']==85 for t in u)==24
        assert sum(t['seconds']==1800 for t in u)==2
        r=session('block-p04')
        assert sum(t['seconds']==30 for t in r)==39
        assert sum(t['seconds']==15 for t in r)==36
        assert sum(t['seconds']==180 for t in r)==2
        assert sum(t.get('cadence')==50 and t['seconds']==35 for t in session('block-p02'))==7
        print('PASS: 40/20, 30/15 and torque bursts')

if __name__=='__main__':
    check()
