"""Verify every eight-week schedule against its offline calendar and downloads."""
from follow import ROOT, OUT, base64, json, zipfile
from verify import fit_steps, merge
from build import stats
from xml.etree import ElementTree as ET

def check():
    payload=json.loads((OUT/'ride.html').read_text().split('const plans=',1)[1].split(';\nconst $=',1)[0])
    catalog=json.loads((OUT/'index.json').read_text())
    assert len(payload)==len(catalog)==15
    count=0
    serials=set()
    for p,c in zip(payload,catalog):
        orig=json.loads((OUT/c['data']).read_text())
        assert p['id']==c['id'] and len(p['weeks'])==8
        with zipfile.ZipFile(OUT/c['download']) as z:
            assert z.testzip() is None
            files=1
            for w in p['weeks']:
                assert len(w['days'])==7 and not w['days'][0]['seconds']
                assert sum(d['seconds'] for d in w['days'])==w['seconds']
                assert abs(sum(d['plannedTss'] for d in w['days'])-w['plannedTss'])<0.01
                assert sum('module' in d for d in w['days'])==(0 if w['week']%4==0 else 2)
                for d in w['days']:
                    if not d['seconds']:
                        assert 'key' not in d
                        continue
                    key=d.pop('key')
                    assert key==f"GY-{p['id']}-W{w['week']:02d}-D{d['day']}"
                    count+=1
                    files+=5
                    for ext in ('fit','zwo'):
                        data=base64.b64decode(d.pop(ext),validate=True)
                        assert data==z.read(f"{ext.upper()}/W{w['week']:02d}/{key}.{ext}")
                    steps=d['slots'][0]['steps']
                    assert sum(t['seconds'] for t in steps)==d['seconds']
                    assert stats(steps)==(d['plannedIf'],d['plannedTss'])
                    seq=[(t['seconds'],t['ftpPercent']) for t in steps]
                    f=z.read(f"FIT/W{w['week']:02d}/{key}.fit")
                    expanded,serial,name,_,_=fit_steps(f,[t.get('cadence') for t in steps])
                    assert expanded==merge(seq) and name==key and serial not in serials
                    serials.add(serial)
                    xml=ET.fromstring(data).find('workout')
                    assert [(int(s.get('Duration')),round(float(s.get('Power'))*100)) for s in xml]==seq
                    assert [int(s.get('Cadence',0)) for s in xml]==[t.get('cadence',0) for t in steps]
                    assert json.loads(z.read(f"JSON/W{w['week']:02d}/{key}.json"))==d
            assert files==len(z.namelist())
            assert p==orig
    main=json.loads((ROOT/'catalog.json').read_text())['plans']
    assert [entry['id'] for entry in main]==[p['id'] for p in payload]
    for i,p in enumerate(payload):
        assert p['level']==['基础','进阶','职业'][i//5]
        assert all((ROOT/main[i][k]).exists() for k in ['guide','data','download'])
        if i>=5:
            assert main[i]['peakTss']>main[i-5]['peakTss']
    def steps(goal,day):
        return payload[10+goal]['weeks'][6]['days'][day-1]['slots'][0]['steps']
    assert [x['seconds']//60 for x in steps(1,2) if x['ftpPercent']==100]==[15,12,12,10,10,8]
    assert sum(x['seconds']==40 for x in steps(2,2))==27
    assert steps(3,6)[-2]['seconds']==15
    assert sum(x['seconds']==40 for x in steps(4,2))==24
    assert count==580
    print('PASS 15 plans, 120 weeks,',count,'workouts')
if __name__=='__main__':
    check()
