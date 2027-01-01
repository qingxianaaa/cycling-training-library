#!/usr/bin/env python3
"""Offline checks of published workout files against plan.json using the Python stdlib."""
import json
import struct
import hashlib
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent

def crc16(data):
    table = [0,0xcc01,0xd801,0x1400,0xf001,0x3c00,0x2800,0xe401,0xa001,0x6c00,0x7800,0xb401,0x5000,0x9c01,0x8801,0x4400]
    crc=0
    for val in data:
        crc=(crc>>4)^table[crc&15]^table[val&15]
        crc=(crc>>4)^table[crc&15]^table[(val>>4)&15]
    return crc

def merge(steps):
    out=[]
    for seconds,power in steps:
        if out and out[-1][1]==power: out[-1]=(out[-1][0]+seconds,power)
        else: out.append((seconds,power))
    return out

def fit_steps(data, cadence_check=None):
    assert data[0]==14 and data[1]==0x10 and data[8:12]==b'.FIT'
    assert int.from_bytes(data[4:8],'little')==len(data)-16
    assert int.from_bytes(data[12:14],'little')==crc16(data[:12])
    assert int.from_bytes(data[-2:],'little')==crc16(data[:-2])
    defs={}; msgs=[]; off=14
    while off<len(data)-2:
        h=data[off];off+=1
        if h&0x40:
            assert data[off:off+2]==b'\0\0'
            global_msg=int.from_bytes(data[off+2:off+4],'little')
            n=data[off+4];off+=5
            fields=[tuple(data[off+j*3:off+(j+1)*3]) for j in range(n)]
            off+=3*n;defs[h&15]=(global_msg,fields)
        else:
            g,fields=defs[h]; vals={}
            for num,size,typ in fields:
                raw=data[off:off+size];off+=size
                vals[num]=raw.rstrip(b'\0').decode('ascii') if typ==7 else int.from_bytes(raw,'little')
            msgs.append((g,vals))
    assert off==len(data)-2
    assert len(msgs)>=3 and msgs[0][0]==0 and msgs[0][1][0]==5 and msgs[1][0]==26 and msgs[1][1][4]==2
    serial=msgs[0][1][3];name=msgs[1][1][8];n=msgs[1][1][6]
    rows=msgs[2:];assert n==len(rows) and n<=50
    labels=[]
    expanded=[];repeat=False
    for i,(g,f) in enumerate(rows):
        assert g==27 and f[254]==i
        if f[1]==0:
            assert f[2]%1000==0 and 0<f[2]<=3600000 and f[3]==4 and f[4]==0
            lo,hi=f[5],f[6];assert lo<=hi<=205 and (lo+hi)%2==0
            target=(lo+hi)//2;assert hi-target==min(5,target)
            labels.append(f.get(0,''))
            expanded.append((f[2]//1000,target))
        else:
            repeat=True;assert f[1]==6 and f[3]==2 and 0<=f[2]<i and f[4]>=2
            block=rows[f[2]:i];assert all(x[1][1]==0 for x in block)
            pattern=[(x[1][2]//1000,(x[1][5]+x[1][6])//2) for x in block]
            labels+=[x[1].get(0,'') for x in block]*(f[4]-1)
            expanded+=pattern*(f[4]-1)
    assert rows[0][1][7]==2 and rows[-1][1][7]==3
    if cadence_check is not None:
        assert labels==[f'{rpm} rpm' if rpm else '' for rpm in cadence_check]
    return merge(expanded),serial,name,n,repeat

def main():
    catalog=json.loads((ROOT/'courses/archive.json').read_text())
    assert len(catalog['plans'])==80
    counts=Counter();names=set();serials=set();repeated=0;max_steps=0
    assert len({i['id'] for i in catalog['plans']})==80
    single=json.loads((ROOT/catalog['sessions']).read_text())
    assert len(single)==len({s['id'] for s in single})==141
    bundle=zipfile.ZipFile(ROOT/'courses/sessions.zip')
    assert bundle.testzip() is None and len(bundle.namelist())==141*5
    hashes=set()
    for item in catalog['plans']:
        p=json.loads((ROOT/item['data']).read_text())
        assert p['id']==item['id'] and p['level']==item['levelZh']
        assert (ROOT/item['guide']).is_file()
        assert len(p['weeks'])==item['weeks']
        counts[p['level']]+=1
        with zipfile.ZipFile(ROOT/item['download']) as z:
            assert z.testzip() is None
            found={'README.txt'}
            assert '休息日' in z.read('README.txt').decode('utf8')
            new=p['id'].startswith('block-')
            if new:
                assert p['evidence'] and all(e['url'].startswith('https://') for e in p['evidence'])
                ET.parse((ROOT/item['guide']).with_name('profile.svg'))
                assert p['weeks'][-1]['plannedTss']<p['weeks'][2]['plannedTss']
            for w in p['weeks']:
                if new:
                    assert sum(d['kind']=='focus' for d in w['days'])==int(w['week']<4)
                    assert abs(sum(d['plannedTss'] for d in w['days'])-w['plannedTss'])<.01
                assert len(w['days'])==7
                assert sum(d['seconds'] for d in w['days'])==w['seconds']
                for d in w['days']:
                    counts['calendar']+=1
                    if d['kind']=='rest':
                        assert d['seconds']==0 and not d['slots']
                        counts['rest']+=1;continue
                    counts['training']+=1
                    expected=merge([(s['seconds'],s['ftpPercent']) for slot in d['slots'] for s in slot['steps']])
                    assert sum(s for s,_ in expected)==d['seconds']
                    key=f"GY-{p['id']}-W{w['week']:02d}-D{d['day']}"
                    fit=f"FIT/W{w['week']:02d}/{key}.fit";zwo=f"ZWO/W{w['week']:02d}/{key}.zwo";found|={fit,zwo}
                    raw=[s for slot in d['slots'] for s in slot['steps']]
                    cadence=[s.get('cadence') for s in raw] if new else None
                    actual,serial,name,steps,repeats=fit_steps(z.read(fit),cadence)
                    assert actual==expected,fit
                    assert serial not in serials and name not in names
                    serials.add(serial);names.add(name)
                    repeated+=repeats;max_steps=max(max_steps,steps);counts['FIT']+=1
                    xml=ET.fromstring(z.read(zwo))
                    assert xml.tag=='workout_file' and xml.findtext('sportType')=='bike'
                    assert all(s.tag=='SteadyState' for s in xml.find('workout'))
                    actual=merge([(int(s.attrib['Duration']),round(float(s.attrib['Power'])*100)) for s in xml.find('workout')])
                    assert actual==expected,zwo
                    if new:
                        assert [int(x.get('Cadence','0')) or None for x in xml.find('workout')]==cadence
                        assert [(int(x.get('Duration')),round(float(x.get('Power'))*100)) for x in xml.find('workout')]==[(s['seconds'],s['ftpPercent']) for s in raw]
                        if p['level']=='基础':
                            assert max(s['ftpPercent'] for s in raw)<=100
                        extra=[f"{ext.upper()}/W{w['week']:02d}/{key}.{ext}" for ext in ('mrc','csv','json')]
                        found.update(extra)
                        assert json.loads(z.read(extra[2]))==d
                        import csv
                        rows=list(csv.reader(z.read(extra[1]).decode().splitlines()))[1:]
                        assert len(rows)==len(raw)
                        points=z.read(extra[0]).decode().split('[COURSE DATA]')[1].strip().splitlines()[:-1]
                        assert len(points)==len(rows)*2
                        elapsed=0
                        for j,(r,t) in enumerate(zip(rows,raw)):
                            assert list(map(int,r[:3]))==[elapsed,t['seconds'],t['ftpPercent']]
                            assert r[3]==str(t.get('cadence',''))
                            for a in (0,1):
                                tm,power=points[j*2+a].split()
                                assert round(float(tm)*60)==elapsed+a*t['seconds'] and int(power)==t['ftpPercent']
                            elapsed+=t['seconds']
                        if d['kind']=='focus':
                            session=next(t for t in single if 'GY-'+t['id']==key)
                            assert session['seconds']==elapsed and session['plan']==p['id']
                            hashes.add(json.dumps(raw,sort_keys=True))
                            for f in extra+[fit,zwo]:
                                assert bundle.read('/'.join([p['level'],p['category'],key,f.split('/')[-1]]))==z.read(f)
                    counts['ZWO']+=1
            assert set(z.namelist())==found
    assert counts==Counter({'基础':20,'进阶':30,'职业':30,'calendar':3094,'rest':956,'training':2138,'FIT':2138,'ZWO':2138}),counts
    assert len(hashes)==141, len(hashes)
    bundle.close()
    if (ROOT/'SHA256SUMS.txt').exists():
        for line in (ROOT/'SHA256SUMS.txt').read_text().splitlines():
            sha,path=line.split('  ',1)
            assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sha,path
    print('PASS',dict(counts),'repeat files',repeated,'max FIT steps',max_steps,'ZIPs',len(catalog['plans']))

if __name__=='__main__': main()
