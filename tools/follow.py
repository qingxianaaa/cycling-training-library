"""Compose ready-to-ride plans using existing traceable session modules."""
import base64
import csv
import json
import zipfile
from pathlib import Path
from build import ROOT, make_day, parts, fmt, save, stats
from export import export

OUT=ROOT/'follow'
LEVELS=['基础','进阶','职业']
GOALS=['耐力','阈值','爬坡','冲刺','比赛']
# Each tuple is (first block Tuesday, Saturday, second block Tuesday, Saturday).
# Beginners only have one demanding day. Thursday/Saturday skill work is light.
MODULES=[
    [('b01','b06','b11','b03'),('b03','b01','b07','b11'),('b03','b01','b04','b11'),
     ('b05','b01','b08','b11'),('b02','b11','b08','b01')],
    [('a12','a11','a01','a17'),('a01','a18','a21','a02'),('a03','a04','a07','a17'),
     ('a05','a06','a15','a13'),('a14','a13','a08','a20')],
    [('a01','a11','a19','p13'),('p08','a07','a02','p05'),('a21','p06','p14','p10'),
     ('a05','p07','p12','p15'),('a13','a20','p01','p10')]]
# Tuesday, Wednesday, Thursday, Friday, Saturday, Sunday in minutes.
MINUTES=[
 [(40,0,40,0,75,30),(45,0,45,0,85,30),(50,0,45,0,95,35),(30,0,30,0,60,0),
  (50,0,45,0,90,35),(55,0,50,0,100,35),(60,0,55,0,110,40),(35,0,30,0,65,0)],
 [(70,60,70,0,135,85),(75,70,75,0,150,90),(85,75,80,0,165,100),(50,40,45,0,90,60),
  (80,75,80,0,165,95),(90,85,90,0,180,100),(95,90,95,0,195,110),(50,45,55,0,105,65)],
 [(140,155,150,45,225,185),(150,165,160,50,240,195),(165,175,175,55,250,210),(90,100,95,0,145,110),
  (165,170,170,55,250,200),(175,185,175,60,260,210),(185,195,180,60,270,220),(100,105,100,0,155,120)]]
ENTRY=['能轻松骑 75 分钟，已习惯每周四骑。没有这项基础先练原库「从零到一小时」。',
       '已稳定每周五骑，适应两小时长骑与间歇，能恢复每周两次重点课。',
       '长期高训练量，已适应连续骑行、四小时长骑及每周两次重点课。']
PHASE=['建立节奏','延长工作段','完成首轮','恢复','转入专项','巩固','重点周','减量与回顾']

LEVELS=['入门','入门提高','进阶','进阶提高','职业']
ENTRY.insert(1,'能轻松骑90分钟，已习惯每周四骑与变速。')
ENTRY.insert(3,'已能恢复每周五骑、两次重点课和三小时以上长骑。')
MINUTES.insert(1,[(50,0,60,0,120,70),(55,0,65,0,130,75),(65,0,70,0,140,80),(35,0,45,0,85,35),
                  (65,0,65,0,135,85),(70,0,75,0,145,90),(75,0,80,0,155,95),(45,0,45,0,85,45)])
MINUTES.insert(3,[(100,105,105,0,195,155),(110,115,115,0,210,165),(120,120,125,0,220,175),(65,70,70,0,125,95),
                  (115,120,120,0,220,175),(125,130,130,0,230,180),(135,140,135,0,240,190),(70,75,80,0,135,100)])
MODULES.insert(1,[('b09','b01','b03','b06'),('b07','b01','a01','b11'),('b04','b09','a03','b01'),
                  ('b05','b02','a05','b11'),('b08','b01','a14','b02')])
MODULES.insert(3,[('a01','a11','a19','a17'),('a21','a18','a02','a19'),('a03','a04','a07','p06'),
                  ('a05','a06','a15','a13'),('a08','a13','a07','a20')])

def module(code):
    return json.loads(next((ROOT/'plans').glob(f'*/block-{code}/plan.json')).read_text())

def endurance(seconds,power):
    out=[]
    while seconds>0:
        n=min(3600,seconds)
        out.append(dict(seconds=n,ftpPercent=power))
        seconds-=n
    return out

def compose(level,goal):
    modules=MODULES[level][goal]
    pid=f"ride-{level+1}{goal+1}"
    sources={}
    weeks=[]
    for index,mins in enumerate(MINUTES[level]):
        w=index+1
        stage=index%4
        codes=modules[0:2] if w<=4 else modules[2:4]
        days=[]
        for i,m in enumerate((0,*mins),1):
            if not m:
                days.append(make_day(i,'休息',[],'rest'))
                continue
            if stage==3 or i==5 or (i==7 and level==0):
                p=50 if i==5 or (i==7 and level==0) else [57,60,61,62,62][level]
                title='轻松恢复' if p==50 else '减量耐力'
            else:
                p=[62,65,66,67,67][level]-(4 if i in (3,7) else 0)
                title='轻松耐力' if i in (3,7) else '稳定耐力'
            if stage!=3 and i in (2,6):
                code=codes[int(i==6)]
                mod=module(code)
                for e in mod['evidence']:
                    sources[e['id']]=e
                focus=next(d for d in mod['weeks'][stage]['days'] if d['kind']=='focus')
                extra=m*60-focus['seconds']
                assert extra>=0,(code,w,extra)
                core=focus['slots'][0]['steps']
                # Keep prescribed pre-fatigue exactly where the source plan puts it.
                steps=core[:-1]+endurance(extra,p)+core[-1:]
                d=make_day(i,mod['name'],steps,'skill' if code in ('b01','b11','a12') else 'focus')
                d.update(module=code,sourceWeek=stage+1,cue=mod['goal']+'。剩余耐力段可按恢复情况缩短，保留放松。')
            else:
                steps=parts('5:48')+endurance(m*60-600,p)+parts('5:46')
                d=make_day(i,title,steps,'recovery' if p==50 else 'endurance')
                d['cue']='保持可以完整交谈，偏累就提前收车。' if stage!=3 else '本周主动减量，不补课。回顾同功率体感和睡眠。'
            days.append(d)
        weeks.append(dict(week=w,phase=PHASE[index],days=days,seconds=sum(d['seconds'] for d in days),
                          plannedTss=round(sum(d['plannedTss'] for d in days),1)))
    return dict(id=pid,name=LEVELS[level]+' · '+GOALS[goal],category=GOALS[goal],level=LEVELS[level],
                eligibility=ENTRY[level],schemaVersion=2,weeks=weeks,evidence=list(sources.values()))

def compile_follow():
    catalog=json.loads((ROOT/'catalog.json').read_text())
    report=['计划,周,小时,表列TSS,重算TSS,超过75%FTP分钟,超过105%FTP分钟']
    for item in catalog['plans']:
        p=json.loads((ROOT/item['data']).read_text())
        for w in p['weeks']:
            steps=[[s for l in d['slots'] for s in l['steps']] for d in w['days']]
            score=sum(stats(s)[1] for s in steps if s)
            mins=[sum(s['seconds'] for day in steps for s in day if s['ftpPercent']>limit)/60 for limit in [75,105]]
            report.append(f"{p['id']},{w['week']},{w['seconds']/3600:.2f},{w['plannedTss']},{score:.1f},{mins[0]:.1f},{mins[1]:.1f}")
    save(OUT/'audit.csv','\n'.join(report)+'\n')
    index=[]
    payload=[]
    doc=[(OUT/'guide.md').read_text()]
    for level in range(5):
        doc += ['## '+LEVELS[level],'',ENTRY[level],'','| 跟练方向 | 8 周预计 TSS | 峰值周时长 | 全套文件 |','|---|---|---|---|']
        for goal in range(5):
            p=compose(level,goal)
            pid=p['id']
            save(OUT/(pid+'.json'),p)
            archive=OUT/(pid+'.zip')
            export(p,archive)
            summary={k:v for k,v in p.items() if k not in ('weeks','evidence')}
            summary.update(data=pid+'.json',download=pid+'.zip',weeklyTss=[round(w['plannedTss']) for w in p['weeks']],
                           weeklySeconds=[w['seconds'] for w in p['weeks']])
            index.append(summary)
            doc.append(f"| [{p['category']}](#{pid}) | "+' → '.join(map(str,summary['weeklyTss']))+f" | {fmt(max(summary['weeklySeconds']))} | [ZIP]({pid}.zip) |")
            with zipfile.ZipFile(archive) as z:
                for w in p['weeks']:
                    for d in w['days']:
                        if d['seconds']:
                            key=f"GY-{pid}-W{w['week']:02d}-D{d['day']}"
                            d['key']=key
                            for ext in ('fit','zwo'):
                                d[ext]=base64.b64encode(z.read(f"{ext.upper()}/W{w['week']:02d}/{key}.{ext}")).decode()
            payload.append(p)
        doc.append('')
    for p in payload:
        pid=p['id']
        doc+=['<a id="'+pid+'"></a>',f"### {p['name']}",'',f"[按周打包的训练文件]({pid}.zip) · [逐段数据和资料依据]({pid}.json)",'',
              '| 周 | 周二 | 周三 | 周四 | 周五 | 周六 | 周日 |','|---|---|---|---|---|---|---|']
        for w in p['weeks']:
            labels=[]
            for d in w['days'][1:]:
                label=d['name']
                if 'module' in d:
                    guide=next(i['guide'] for i in catalog['plans'] if i['id']=='block-'+d['module'])
                    label=f'[{label}](../{guide})'
                labels.append(label+(' '+fmt(d['seconds']) if d['seconds'] else ''))
            doc.append(f"| {w['week']} | "+' | '.join(labels)+' |')
        doc+=['','周一休息。主课链接展示原模块，具体时长以本表与跟练包为准。','']
    save(OUT/'index.json',index)
    save(OUT/'README.md','\n'.join(doc))
    save(OUT/'ride.html',(OUT/'template.html').read_text().replace('/*DATA*/',json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')))

if __name__=='__main__':
    compile_follow()
