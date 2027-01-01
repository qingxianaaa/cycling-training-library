"""Export one plan, week or day. No network, no third-party dependencies."""
import argparse, csv, io, json, struct, zipfile, zlib
from pathlib import Path
from xml.etree import ElementTree as ET
from verify import crc16
ROOT = Path(__file__).resolve().parents[1]

def put(z, name, body):
    info = zipfile.ZipInfo(name)
    info.compress_type = zipfile.ZIP_DEFLATED
    z.writestr(info, body)

def fit(key, steps):
    # Store repeated runs using FIT repeat_until_steps_cmplt, no nested loops.
    rows = []
    i = 0
    while i < len(steps):
        best = (0, 1, 1)
        for n in range(1, (len(steps)-i)//2+1):
            count = 1
            while steps[i:i+n] == steps[i+n*count:i+n*(count+1)]:
                count += 1
            best = max(best, ((count-1)*n-1, n, count))
        gain, n, count = best
        if gain <= 0:
            n = count = 1
        start = len(rows)
        for j, step in enumerate(steps[i:i+n], i):
            p = step['ftpPercent']
            rpm = step.get('cadence')
            label = f'{rpm} rpm' if rpm else ''
            rows.append((len(rows),0,step['seconds']*1000,4,0,p-min(5,p),p+min(5,p),
                         2 if j==0 else 3 if j==len(steps)-1 else 0,label.encode()))
        if count>1:
            rows.append((len(rows),6,start,2,count,0,0,0,b''))
        i += n*count
    assert len(rows)<=50
    pack = struct.pack
    def message(idx, num, fields, fmt, values):
        definition = pack('<BBBH B',64+idx,0,0,num,len(fields))+bytes(a for f in fields for a in f)
        return definition + b''.join(pack('<B'+fmt,idx,*v) for v in values)
    serial = zlib.crc32(key.encode()) or 1
    body = message(0,0,[(0,1,0),(1,2,132),(2,2,132),(3,4,140),(4,4,134)],
                   'BHHII',[(5,255,1,serial,1167696000)])
    body += message(1,26,[(4,1,0),(6,2,132),(8,32,7)],'BH32s',[(2,len(rows),key.encode())])
    body += message(2,27,[(254,2,132),(1,1,0),(2,4,134),(3,1,0),(4,4,134),
                          (5,4,134),(6,4,134),(7,1,0),(0,12,7)],'HBIBIIIB12s',rows)
    header = pack('<BBHI4s',14,16,2100,len(body),b'.FIT')
    file = header+pack('<H',crc16(header))+body
    return file + pack('<H',crc16(file))

def zwo(key, title, steps):
    root = ET.Element('workout_file')
    for k,v in [('author','Cycling Training Library'),('name',key+' '+title),
                ('description','按当前FTP缩放。踏频仅供参考，短加速不追峰值。'),('sportType','bike')]:
        ET.SubElement(root,k).text=v
    workout = ET.SubElement(root,'workout')
    for step in steps:
        attrs = dict(Duration=str(step['seconds']),Power=str(step['ftpPercent']/100))
        if 'cadence' in step:
            attrs['Cadence']=str(step['cadence'])
        ET.SubElement(workout,'SteadyState',attrs)
    return ET.tostring(root,encoding='utf-8',xml_declaration=True)

def text_formats(steps, ftp):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(['start_s','duration_s','ftp_percent','cadence_rpm','watts'])
    points = []
    elapsed = 0
    for t in steps:
        p, dur = t['ftpPercent'],t['seconds']
        watts = round(ftp*p/100) if ftp else ''
        writer.writerow([elapsed,dur,p,t.get('cadence',''),watts])
        points.extend([(elapsed,p,watts),(elapsed+dur,p,watts)])
        elapsed += dur
    yield 'csv',buf.getvalue()
    for ext,unit,i in [('mrc','PERCENT',1),('erg','WATTS',2)]:
        if i==2 and not ftp:
            continue
        lines = ['[COURSE HEADER]','VERSION = 2','UNITS = ENGLISH','DESCRIPTION = Cycling Training Library',
                 'MINUTES\t'+unit,'[END COURSE HEADER]','[COURSE DATA]']
        lines.extend(f'{r[0]/60:.6f}\t{r[i]}' for r in points)
        yield ext,'\r\n'.join(lines+['[END COURSE DATA]',''])

def export(plan, path, week=None, day=None, ftp=None, extras=True):
    days = [(w['week'],d) for w in plan['weeks'] if week in (None,w['week'])
            for d in w['days'] if day in (None,d['day']) and d['seconds']]
    if not days:
        raise ValueError('日期无效或为休息日')
    with zipfile.ZipFile(path,'w') as z:
        put(z,'README.txt',plan['name']+'\n'+plan['eligibility']+'\n休息日无文件。ZWO 为 FTP 比例，FIT 为上下5个百分点。踏频可调整。\n')
        for w,d in days:
            key = f"GY-{plan['id']}-W{w:02d}-D{d['day']}"
            steps = [s for slot in d['slots'] for s in slot['steps']]
            if plan.get('schemaVersion')==1:
                # Preserve the legacy device IDs and original encoding.
                with zipfile.ZipFile(ROOT/'plans'/LEVEL[plan['level']]/plan['id']/(key.rsplit('-W',1)[0]+'.zip')) as old:
                    for ext in ('fit','zwo'):
                        f = f'{ext.upper()}/W{w:02d}/{key}.{ext}'
                        put(z,f,old.read(f))
            else:
                put(z,f'FIT/W{w:02d}/{key}.fit',fit(key,steps))
                put(z,f'ZWO/W{w:02d}/{key}.zwo',zwo(key,d['name'],steps))
            if extras:
                for ext,value in text_formats(steps,ftp):
                    put(z,f'{ext.upper()}/W{w:02d}/{key}.{ext}',value)
                put(z,f'JSON/W{w:02d}/{key}.json',json.dumps(d,ensure_ascii=False,indent=2))

LEVEL = {'基础':'basic','进阶':'advanced','职业':'professional'}
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan')
    parser.add_argument('--week',type=int)
    parser.add_argument('--day',type=int)
    parser.add_argument('--ftp',type=int)
    parser.add_argument('-o',type=Path)
    args=parser.parse_args()
    if args.day is not None and args.week is None or args.ftp is not None and args.ftp<=0:
        parser.error('单日需同时指定周次，FTP 必须为正数')
    plans=json.loads((ROOT/'catalog.json').read_text())['plans']
    plans+=json.loads((ROOT/'courses/archive.json').read_text())['plans']
    item=next((p for p in plans if p['id']==args.plan),None)
    if not item:
        parser.error('未找到课程')
    out=args.o or Path(args.plan+'-export.zip')
    if out.exists():
        parser.error('目标文件已存在，请用 -o 指定新文件')
    export(json.loads((ROOT/item['data']).read_text()),out,args.week,args.day,args.ftp)
    print(out)
