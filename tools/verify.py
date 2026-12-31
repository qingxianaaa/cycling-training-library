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

def fit_steps(data):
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
    expanded=[];repeat=False
    for i,(g,f) in enumerate(rows):
        assert g==27 and f[254]==i
        if f[1]==0:
            assert f[2]%1000==0 and 0<f[2]<=3600000 and f[3]==4 and f[4]==0
            lo,hi=f[5],f[6];assert lo<=hi<=205 and (lo+hi)%2==0
            target=(lo+hi)//2;assert hi-target==min(5,target)
            expanded.append((f[2]//1000,target))
        else:
            repeat=True;assert f[1]==6 and f[3]==2 and 0<=f[2]<i and f[4]>=2
            block=rows[f[2]:i];assert all(x[1][1]==0 for x in block)
            pattern=[(x[1][2]//1000,(x[1][5]+x[1][6])//2) for x in block]
            expanded+=pattern*(f[4]-1)
    assert rows[0][1][7]==2 and rows[-1][1][7]==3
    return merge(expanded),serial,name,n,repeat

def main():
    catalog=json.loads((ROOT/'catalog.json').read_text())
    assert len(catalog['plans'])==33
    counts=Counter();names=set();serials=set();repeated=0;max_steps=0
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
            for w in p['weeks']:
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
                    actual,serial,name,steps,repeats=fit_steps(z.read(fit))
                    assert actual==expected,fit
                    assert serial not in serials and name not in names
                    serials.add(serial);names.add(name)
                    repeated+=repeats;max_steps=max(max_steps,steps);counts['FIT']+=1
                    xml=ET.fromstring(z.read(zwo))
                    assert xml.tag=='workout_file' and xml.findtext('sportType')=='bike'
                    assert all(s.tag=='SteadyState' for s in xml.find('workout'))
                    actual=merge([(int(s.attrib['Duration']),round(float(s.attrib['Power'])*100)) for s in xml.find('workout')])
                    assert actual==expected,zwo
                    counts['ZWO']+=1
            assert set(z.namelist())==found
    assert counts==Counter({'基础':9,'进阶':9,'职业':15,'calendar':1778,'rest':484,'training':1294,'FIT':1294,'ZWO':1294}),counts
    assert repeated==4 and max_steps==32
    if (ROOT/'SHA256SUMS.txt').exists():
        for line in (ROOT/'SHA256SUMS.txt').read_text().splitlines():
            sha,path=line.split('  ',1)
            assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sha,path
    print('PASS',dict(counts),'repeat files',repeated,'max FIT steps',max_steps,'ZIPs',len(catalog['plans']))

if __name__=='__main__': main()
