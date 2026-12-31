"""Build the four-week specialist blocks and the complete public index."""
import csv, json, hashlib
from pathlib import Path
from export import ROOT, export, LEVEL, put
import zipfile

def save(path, obj):
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n' if not isinstance(obj,str) else obj)

def step(spec):
    value,_,cad = spec.partition('@')
    t,p = value.split(':')
    seconds = int(t[:-1]) if t.endswith('s') else int(float(t)*60)
    assert 0<seconds<=3600 and 0<int(p)<=200
    return dict(seconds=seconds,ftpPercent=int(p),**({'cadence':int(cad)} if cad else {}))

def parts(spec):
    result=[]
    for s in spec.split('+'):
        t,p=s.split(':')
        if 's' not in t:
            while float(t)>60:
                result.append(step('60:'+p))
                t=str(float(t)-60)
        result.append(step(t+':'+p))
    return result

def parse(spec):
    out=[]
    for segment in spec.split(';'):
        if '*' not in segment:
            out+=parts(segment)
            continue
        reps,block=segment.split('*')
        sets,n=map(int,('1x'+reps if 'x' not in reps else reps).split('x'))
        pieces=block.split('/')
        for group in range(sets):
            if group:
                out+=parts(pieces[2])
            for i in range(n):
                out+=parts(pieces[0])
                if len(pieces)>1 and (i<n-1 or pieces[0].startswith('40s:')):
                    out+=parts(pieces[1])
    return out

def duration(steps):
    return sum(s['seconds'] for s in steps)

def stats(steps):
    # Approximate planned IF using complete 30-second rolling windows only.
    from collections import deque
    window=deque()
    total=acc=count=0
    for s in steps:
        p=s['ftpPercent']
        for _ in range(s['seconds']):
            window.append(p)
            acc+=p
            if len(window)==30:
                total+=(acc/3000)**4
                count+=1
                acc-=window.popleft()
    intensity=(total/count)**0.25
    return round(intensity,3),round(duration(steps)*intensity**2/36,1)

def fmt(seconds):
    h,r=divmod(seconds,3600)
    m,s=divmod(r,60)
    return (f'{h}时' if h else '')+(f'{m}分' if m else '')+(f'{s}秒' if s else '') or '—'

def desc(steps):
    def label(s):
        return fmt(s['seconds'])+' '+str(s['ftpPercent'])+'%'+(' / '+str(s['cadence'])+'转' if s.get('cadence') else '')
    return ' → '.join(map(label,steps))

def chart(steps,x,y,width,height):
    result=[]
    for s in steps:
        power=s['ftpPercent']
        w=width*s['seconds']/duration(steps)
        h=height*power/180
        color=('#9bafbc' if power<=55 else '#237b99' if power<=75 else '#2d906b' if power<88
               else '#ce8c24' if power<=105 else '#d45332' if power<=130 else '#933e81')
        result.append(f'<rect x="{x:.2f}" y="{y-h:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{color}"/>')
        x+=w
    return ''.join(result)

def make_day(i,title,steps,kind):
    seconds=duration(steps)
    intensity,tss=stats(steps) if steps else (0,0)
    return dict(day=i,weekday='周'+'一二三四五六日'[i-1],name=title,kind=kind,seconds=seconds,
                plannedIf=intensity,plannedTss=tss,slots=[dict(title=title,seconds=seconds,steps=steps)] if steps else [])

def easy(i,mins):
    if not mins:
        return make_day(i,'休息',[],'rest')
    recovery=mins<0
    spec=f"5:48+{abs(mins)-10}:{50 if recovery else 62}+5:46"
    return make_day(i,'恢复骑' if recovery else '耐力骑',parts(spec),'recovery' if recovery else 'endurance')

def schedule(level,pattern,week,code):
    # Each list is Monday to Sunday. The zero-based key position is overridden below.
    base={
        '基础':{'A':(1,[0,0,0,25,0,35,0]),'B':(3,[0,35,0,0,0,55,0]),'C':(5,[0,35,0,30,0,0,0])},
        '进阶':{'A':(1,[0,0,70,55,0,135,70]),'B':(3,[0,75,55,0,0,145,75]),'C':(5,[0,80,50,80,0,0,75])},
        '职业':{'A':(1,[0,0,155,140,-60,240,150]),'B':(3,[0,150,130,0,-60,240,150]),'C':(5,[0,165,145,135,0,0,180])}}
    key,mins=base[level][pattern]
    if code=='p11':
        key,mins=6,[0,145,140,105,0,180,0]
    if week==4:
        mins={'基础':[0,20,0,0,0,30,0],'进阶':[0,55,0,45,0,100,50],
              '职业':[0,100,0,90,-45,150,90]}[level]
        return None,mins
    if code in ('b01','b11'):
        mins[5]=[30,35,40][week-1]
    if code in ('a11','a17','p05','p09','p11','p13','p15'):
        # Longer main work replaces some endurance time rather than stacking it.
        mins[1]-=10*(week-1)
    return key,mins

def support(code,week,minutes,index):
    # One secondary, sub-threshold skill session. It replaces existing minutes.
    if code in ('p01','p04','p08','p10','a07','a08','a19','a21'):
        name='配速巩固'
        body=['2*8:85/4:55','2*10:86/4:55','2*8:85/4:55'][week-1]
    elif code in ('p02','p03','p06','p14','a03','a04','a16'):
        name='自然转速与轻档快踩'
        body=['4*1:65@90/2:60','5*1:65@95/2:60','4*1:65@95/2:60'][week-1]
    elif code in ('p07','p12','p15','a05','a06','a15'):
        name='节奏转巡航'
        body=['3*4:82/3:65','3*5:83/3:65','3*4:82/3:65'][week-1]
    else:
        name='稳定节奏'
        body=['2*8:82/4:55','2*10:83/4:55','2*8:82/4:55'][week-1]
    core=parse(body)
    rest=minutes*60-1200-duration(core)
    assert rest>0
    steps=parts('10:55')+core+parts(f'{rest/60}:62+10:48')
    assert duration(steps)==minutes*60
    return make_day(index+1,name,steps,'support')

def build():
    src=ROOT/'courses'
    evidence={}
    for k,typ,url,note in csv.reader((src/'evidence.tsv').read_text().splitlines(),delimiter='\t'):
        if url.isdigit():
            url='https://pubmed.ncbi.nlm.nih.gov/'+url+'/'
        evidence[k]=dict(id=k,title=typ,url=url,note=note)
    cat=json.loads((src/'legacy.json').read_text())
    cat['date']='2027-01-01'
    cat['sessions']='courses/sessions.json'
    sessions=[]
    table=['# 专项训练 · 四周小周期','',
           '每套从熟悉动作、增加刺激、专项练习到减量。选一套独立执行，不和原有周表相加。点课程名查看逐日步骤、强度图和出处。','']
    for row in (src/'blocks.tsv').read_text().splitlines():
        if row.startswith('#') or not row:
            continue
        meta,*specs=row.split('|')
        code,category,name,refs,pattern,goal=meta.split(' ',5)
        assert len(specs)==3
        level={'b':'基础','a':'进阶','p':'职业'}[code[0]]
        folder=LEVEL[level]
        pid='block-'+code
        rel=f'plans/{folder}/{pid}'
        directory=ROOT/rel
        directory.mkdir(parents=True,exist_ok=True)
        secondary=level=='职业' or code in ('a03','a04','a05','a06','a07','a08','a15','a16','a19','a21')
        if secondary:
            refs+='C' if code in ('p02','p03','p06','p14','a03','a04','a16') else 'L'
        sources=[evidence[k] for k in dict.fromkeys('G'+refs+('E' if level=='职业' else ''))]
        entry={'基础':'已能连续轻松骑60分钟，能完成基础换挡，先从第一周试骑。',
               '进阶':'最近数周能稳定训练约6小时/周，完成过90分钟耐力骑和分段练习。',
               '职业':'长期结构化训练，近期能恢复约12–16小时/周，适应长骑和该类间歇。'}[level]
        if level=='基础' and pattern=='A':
            entry='已能轻松连续骑30分钟。首次骑车可先选原库从零到一小时。'
        warm='5:48+5:58' if level=='基础' else '5:50+5:60+5:70'
        cool='5:47' if level=='基础' else '10:48'
        weeks=[]
        guide=[f'# {name}','','[返回专项索引](../../../courses/README.md) · [完整包](GY-'+pid+'.zip) · [数据](plan.json)','',
               f'**{level} / {category}**　{entry}','','**练习重点**　'+goal+'。','',
               '这是四周专项改编，前三周每周一堂主课，部分另配技术或次阈值辅助课。不是任何选手原表或经试验验证的完整周期。第4周只做减量。','',
               '轻松段能交谈。主课末段如无法维持动作就结束工作段，不补做。次日明显疲惫则休息，未恢复就重复或退回前一周。胸痛、晕厥或异常气短立即停止并就医。','',
               '踏频为可选提示。短加速宜用阻力模式，功率为示例，不追求瞬时命中。低转不适请减阻并恢复自然踏频。','',
               '![每周计划负荷与逐日功率](profile.svg)','','横轴按当天时长缩放，虚线为 FTP。灰蓝绿黄橙紫依次为恢复、耐力、节奏、甜区至阈值、高强、短冲。','']
        if level=='基础':
            guide+=['入门快段保持可控，主观用力不超过 5/10，仍能说话。没有可靠 FTP 时按体感骑，勿照搬固定瓦数。','']
        if code[1:]=='01':
            table+=['## '+level,'','| 方向 | 计划 | 前三周主课总时长（含热身放松） | 训练文件 |','|---|---|---|---|']
        svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1120" viewBox="0 0 1000 1120"><rect width="100%" height="100%" fill="#f5f9fb"/><g font-family="sans-serif" fill="#123849">']
        for w,phase in enumerate(('适应','递进','专项','减量'),1):
            key,minutes=schedule(level,pattern,w,code)
            days=[easy(i,m) for i,m in enumerate(minutes,1)]
            if key is not None:
                if secondary:
                    idx=3 if key==1 else 1
                    days[idx]=support(code,w,minutes[idx],idx)
                steps=parts(warm)+parse(specs[w-1])+parts(cool)
                days[key]=make_day(key+1,name+' · '+phase,steps,'focus')
                sessions.append(dict(id=f'{pid}-W0{w}-D{key+1}',plan=pid,week=w,day=key+1,
                                     level=level,category=category,name=days[key]['name'],seconds=duration(steps),
                                     data=rel+'/plan.json',guide=rel+'/README.md',download=rel+'/GY-'+pid+'.zip'))
            seconds=sum(d['seconds'] for d in days)
            tss=round(sum(d['plannedTss'] for d in days),1)
            weeks.append(dict(week=w,phase=phase,seconds=seconds,plannedTss=tss,days=days))
            guide += [f'## 第 {w} 周 · {phase} · {fmt(seconds)} · 估算 TSS {tss}','','| 日期 | 训练 | 时长 | IF | TSS |','|---|---|---:|---:|---:|']
            y=30+(w-1)*276
            svg.append(f'<text x="20" y="{y}" font-size="22">W{w}   /   {seconds/3600:.1f} h   /   TSS {tss}</text><rect x="365" y="{y-16}" width="{tss*.55}" height="15" fill="#237b99"/>')
            for d in days:
                guide.append('| {weekday} | {name} | '.format(**d)+fmt(d['seconds'])+f" | {d['plannedIf']} | {d['plannedTss']} |")
                if not d['seconds']:
                    continue
                steps=d['slots'][0]['steps']
                off=y+24+d['day']*29
                svg.append(f"""<text x="20" y="{off}" font-size="16">D{d['day']} · {d['seconds']/60:g} min</text>""")
                svg+=chart(steps,170,off,805,26)
                svg.append(f'<path d="M170 {off-14.44}h805" stroke="#213848" stroke-dasharray="4 5"/>')
            guide+=['','<details><summary>展开当天步骤（时长、FTP 百分比、可选踏频）</summary>','']
            for d in days:
                if d['seconds']:
                    guide+=['**'+d['weekday']+'**　'+desc(d['slots'][0]['steps']),'']
            guide+=['</details>','']
        guide+=['## 来源与边界','','以下资料分别支持训练原则或局部结构。每周排布、功率目标、恢复及进阶均由课程库设计，没有把峰值功率、心率或最大努力直接换算成 FTP。','']
        guide += [f"- [{s['title']} · {s['id']}]({s['url']})　{s['note']}" for s in sources]
        save(directory/'profile.svg',''.join(svg)+'</g></svg>\n')
        save(directory/'README.md','\n'.join(guide)+'\n')
        plan=dict(schemaVersion=2,id=pid,name=name,level=level,category=category,goal=goal,eligibility=entry,
                  sourceKind='公开资料改编',evidence=sources,weeks=weeks)
        save(directory/'plan.json',plan)
        export(plan,directory/f'GY-{pid}.zip')
        cat['plans'].append(dict(id=pid,level=folder,levelZh=level,name=name,category=category,sourceKind=plan['sourceKind'],
             weeks=4,firstSeconds=weeks[0]['seconds'],peakSeconds=max(w['seconds'] for w in weeks),
             peakTss=round(max(w['plannedTss'] for w in weeks)),trainingDays=sum(d['seconds']>0 for w in weeks for d in w['days']),
             guide=rel+'/README.md',data=rel+'/plan.json',download=rel+f'/GY-{pid}.zip'))
        times=' / '.join(fmt(s['seconds']) for s in sessions[-3:])
        table.append(f'| {category} | [{name}](../{rel}/README.md) | {times} | [ZIP](../{rel}/GY-{pid}.zip) |')
    with zipfile.ZipFile(src/'sessions.zip','w') as bundle:
        for session in sessions:
            key='GY-'+session['id']
            with zipfile.ZipFile(ROOT/session['download']) as z:
                for name in z.namelist():
                    if '/'+key+'.' in name:
                        put(bundle,session['level']+'/'+session['category']+'/'+key+'/'+name.split('/')[-1],z.read(name))
    save(src/'sessions.json',sessions)
    save(src/'README.md','\n'.join(table)+'\n')
    save(ROOT/'catalog.json',cat)
    save(ROOT/'README.md',(src/'intro.md').read_text()+'\n'+(src/'legacy.md').read_text().replace('# 骑行训练课程库 · Cycling Training Library','## 原版长周期 · 33 套',1).replace('全库 **33','原版 **33'))
    from follow import compile_follow
    compile_follow()
    files=['README.md','VERIFICATION.md','catalog.json']
    files+= [f.relative_to(ROOT).as_posix() for dr in ['plans','tools','courses','follow'] for f in (ROOT/dr).rglob('*')
             if f.is_file() and '__pycache__' not in f.parts]
    save(ROOT/'SHA256SUMS.txt',''.join(hashlib.sha256((ROOT/f).read_bytes()).hexdigest()+'  '+f+'\n' for f in sorted(files)))

if __name__=='__main__':
    build()
