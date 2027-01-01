"""Compose ready-to-ride plans using existing traceable session modules."""
import base64
import json
import zipfile
from build import ROOT, make_day, parts, fmt, save, parse
from export import export

OUT=ROOT/'follow'
LEVELS=['基础','进阶','职业']
GOALS=['耐力','阈值','爬坡','冲刺','比赛变速']
# Each tuple is (first block Tuesday, Saturday, second block Tuesday, Saturday).
# Beginners only have one demanding day. Thursday/Saturday skill work is light.
MODULES=[
    [('b01','b06','b11','b03'),('b03','b01','b07','b11'),('b03','b01','b04','b11'),
     ('b05','b01','b08','b11'),('b02','b11','b08','b01')],
    [('a01','a11','a19','a17'),('a21','a02','a01','a19'),('a03','a04','a07','a17'),('a05','a06','a15','a13'),('a14','a13','a08','a20')],
    [('a01','a11','a21','p13'),('a21','a09','p08','p09'),('a03','p06','a07','p10'),('a05','a06','p12','p15'),('p02','a13','p01','p10')]]
# Tuesday, Wednesday, Thursday, Friday, Saturday, Sunday in minutes.
MINUTES=[
 [(40,0,40,0,75,30),(45,0,45,0,85,30),(50,0,45,0,95,35),(30,0,30,0,60,0),
  (50,0,45,0,90,35),(55,0,50,0,100,35),(60,0,55,0,110,40),(35,0,30,0,65,0)],
 [(85,90,85,0,160,90),(90,95,95,0,175,100),(100,105,100,0,190,110),(60,60,55,0,110,65),
            (95,105,100,0,190,105),(105,110,105,0,205,115),(115,120,110,0,220,125),(65,55,65,0,120,75)],
 [(165,180,155,55,240,195),(175,195,165,60,255,210),(190,205,180,65,270,225),(100,110,100,0,165,120),
            (185,205,180,60,270,215),(195,215,190,65,285,225),(210,225,195,70,300,240),(100,120,100,0,180,135)]]
PHASE=['建立节奏','延长工作段','完成首轮','恢复','转入专项','巩固','重点周','减量与回顾']

def module(code):
    return json.loads(next((ROOT/'plans').glob(f'*/block-{code}/plan.json')).read_text())

def endurance(seconds,power):
    out=[]
    while seconds>0:
        n=min(3600,seconds)
        out.append(dict(seconds=n,ftpPercent=power))
        seconds-=n
    return out

# Professional sessions retain the sequencing of the public examples.
# The stage lengths, rests and power settings are explicitly edited here.
RIDERS=[
 ('托马斯','多日赛耐力','连续三天骑长距离，第三天还能稳稳地守住节奏。',
  'https://www.theguardian.com/lifeandstyle/2014/jul/03/how-i-train-geraint-thomas-tour-de-france',
  '本人谈到休赛期连骑三天长距离、第四天轻松骑。采用周二至周四连续骑、周五恢复的节奏。'),
 ('埃费内普尔','计时与突围','把长段拆成越来越短的几段，最后八分钟也要和开头一样稳。',
  'https://cyclingflash.com/news/remco-evenepoel-reveals-insights-from-altitude-camp-and-shares-his-ftp',
  '训练营报道中的六段依次为 15、12、12、10、10、8 分钟。第七周保留时长，改用相对功率。'),
 ('兰达','山地爬坡','在坡上换挡调节踏频，到了最后一座坡还能再提一次速。',
  'https://lecol.cc/blogs/content/training-pro-team-training-mikel-landa-climbing-guide',
  '本人分享交替踏频爬坡、40 秒变速和长坡接进攻。保留动作顺序，以相对功率替代绝对瓦数差。'),
 ('卡文迪什','终点冲刺','跟住最后一段提速，等到终点前再把速度放出来。',
  'https://en.bici.pro/training/preparazione/cavendish-astana-how-to-work-towards-giro-tour/',
  '车队教练谈到略高于阈值骑两三分钟再冲刺。本计划把冲线练习放在长骑末段。'),
 ('波加查与 UAE','起伏路进攻','短坡上先用重一点的档发力，越过坡顶换轻档继续加速。',
  'https://www.cyclingweekly.com/fitness/training/how-tadej-pogacar-and-uae-team-emirates-train-to-be-the-1-team-in-cycling',
  '低转接快踩取自波加查的公开训练。40/20 来自车队训练实例，第三周和第七周分别完成两种练习。')]
AIMS=[
 ['后半程保持和出发时一样的节奏。','把每一段骑匀，先学会留力。','在坡脚提前换挡，坐稳再加力。','练顺起步和换挡，轻快地把速度带起来。','跟着前车变速，提速过后尽快找回呼吸。'],
 ['先骑一段长距离，再把功率稳在节奏区。','从八分钟一组练起，逐渐延长在阈值附近的时间。','交替练长坡配速和短坡加速，最后在长骑后爬坡。','先练短距离加速，再练跟住领骑后冲线。','反复追击和回落，把下一次加速也骑好。']]
ENTRY=['能轻松骑完 75 分钟，每周骑四天。','每周骑五天，能连续骑三个小时，已经在练间歇。','每周骑六天，习惯四到五小时的长骑和一周两次重点训练。']


def specialist(goal,k,saturday):
    # k indexes the six loading weeks. Return a placement and a coaching cue.
    if goal==0:
        if saturday:
            n=[12,16,20,18,22,25][k]
            return '长骑后稳住节奏',parse(f'2*{n}:86/6:57'),'late','前半程别抢速度。最后两段保持坐姿，把第二段骑得和第一段一样稳。'
        return None
    if goal==1:
        if saturday:
            n=[20,25,30,32,36,40][k]
            return '后程独走',parts(f'{n}:93'),'late','在最后一段收低上身，放松肩膀，尽量别让功率忽高忽低。'
        lengths=[[12,10,8],[15,12,10,8],[15,12,12,10,8],[15,12,10,10,8],[15,12,12,10,10,8],[15,12,12,10,10,8]][k]
        p=[96,96,97,98,98,100][k]
        return '递减阈值阶梯',parts('+5:55+'.join(f'{m}:{p}' for m in lengths)),'early','从最长的一段开始，组间轻踩五分钟。随着时间缩短，继续守住原来的功率。'
    if goal==2:
        if saturday:
            a=[20,25,30,30,35,40][k]
            n=[2,2,3,3,4,4][k]
            return '长坡接进攻',parse(f'{a}:91+20:60;{n}*4:99+1:115'),'late','第一座坡留一点力。第二座坡每稳骑四分钟就加速一分钟，随后回到阈值附近。'
        if k<3:
            rpm=[70,65,60][k]
            p=[92,95,98][k]
            hill=parse(f'3*3:{p}@{rpm}+2:{p}@90')
            return '换踏频爬坡',hill+parts('30:60')+hill,'early','每三分钟换轻档，提转两分钟。换挡前后保持功率平稳，关节不舒服就用自然踏频。'
        n=[3,4,4][k-3]
        hill=parse(f'{n}*40s:{[112,115,118][k-3]}+40s:74')+parts('40s:115')
        return '坡上四十秒变速',hill+parts('8:56')+hill+parts('8:56')+hill,'early','四十秒加速，四十秒缓一缓。最后一次加速过坡顶，然后轻踩下坡。'
    if goal==3 and saturday:
        n=[2,3,3,3,4,4][k]
        secs=[120,120,150,150,165,180][k]
        return '跟车后冲线',parse(f'{n}*{secs}s:103+15s:{[145,150,155,160,165,170][k]}/6:50'),'late','长骑结束前，先顶住领骑的速度，再换挡冲十五秒。每次之间轻踩六分钟，动作散了就收车。'
    if goal==4 and saturday:
        n=[3,4,5,4,5,6][k]
        return '连续短坡追击',parse(f'{n}*2:96+30s:132+2:90/4:55'),'late','短坡上加速三十秒，过顶后接着踩两分钟。别在坡顶直接松腿。'
    return None

CUES={
    'b01': '保持脚下的力道不变，试着转快一点。坐垫上开始弹跳就慢下来。',
    'b02': '快骑一分钟，接着轻松踩一分钟。快段也要能说完一句话。',
    'b03': '先找个能稳住呼吸的节奏，下一段尽量照着第一段骑。',
    'b04': '到坡脚就换轻档，坐稳再发力。膝盖不舒服就减阻。',
    'b05': '先让车滚起来，再坐着平顺加速。这几秒重点练换挡和踩踏配合。',
    'b06': '后半程再骑一次相同的功率，留意呼吸和腿上的感觉。',
    'b07': '第一段收着点，最后一段还有余力就对了。',
    'b08': '轮到你领骑时提一点速，退回队尾就收力，跟住前车。',
    'b11': '轻松骑一会儿再加快转速，保持上身安静。',
    'a01': '前两分钟压住速度，最后两分钟也保持同样的力道。',
    'a02': '加速一分钟后收一点力，脚下继续踩，别滑行。',
    'a03': '上坡坐稳，踩得吃力就换轻一档。',
    'a04': '坡变陡时换挡，缓下来就把转速带回去。',
    'a05': '每次只加速六秒。等呼吸平稳了再做下一次。',
    'a06': '先跟住领骑的节奏，最后十几秒换挡冲线。',
    'a07': '每趟爬四分钟。看看最后一趟能不能像第一趟一样稳。',
    'a08': '快踩三十秒，松十五秒。后面几次跟不上就提前结束这一组。',
    'a11': '把前后两段骑到同样的功率，看看后半程的呼吸变化。',
    'a13': '追上前车后收一点力，保持巡航速度。',
    'a14': '轮到你领骑时加速一分钟，随后回到队尾，边骑边缓。',
    'a15': '三十秒里把力量分匀，最后几秒也要踩得顺。',
    'a17': '长骑后还有两趟短坡。第一趟留点力，第二趟守住相同的节奏。',
    'a19': '每趟五分钟，第一分钟别冲，最后一分钟仍能守住功率。',
    'a20': '把每个起伏都当成一次追击。过坡顶就稍微收力，给下一次加速留点余地。',
    'a21': '每段八分钟。肩膀放松，最后两分钟也别左右摇晃。',
    'p12': '先提速六秒，接着顶住二十四秒。每次都从相近的速度开始。',
}

def compose(level,goal):
    modules=MODULES[level][goal]
    pid=f"plan-{level+1}{goal+1}"
    sources={}
    weeks=[]
    if level==2:
        rider,role,aim,url,note=RIDERS[goal]
        sources['WT']=dict(id='WT',title=rider,url=url,note=note)
    else:
        rider=role=''
        aim=AIMS[level][goal]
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
                p=50 if i==5 or (i==7 and level==0) else [58,62,62][level]
                title='轻松恢复' if p==50 else '减量耐力'
            else:
                p=[62,68,69][level]-(5 if i in (3,7) else 0)
                title='轻松耐力' if i in (3,7) else '稳定耐力'
            if stage!=3 and i in (2,6):
                code=codes[int(i==6)]
                mod=module(code)
                custom=specialist(goal,stage+3*(index//4),i==6) if level==2 else None
                for e in mod['evidence']:
                    if not custom or e['id'] in ('G','E','D','L','V','S','Q'):
                        sources[e['id']]=e
                if custom:
                    title,body,place,cue=custom
                    warm=parts('5:50+5:60+5:70')
                    cool=parts('10:48')
                else:
                    focus=next(d for d in mod['weeks'][stage]['days'] if d['kind']=='focus')
                    core=focus['slots'][0]['steps']
                    title=mod['name']
                    warm,body,cool=core[:2],core[2:-1],core[-1:]
                    place='late' if code in ('a11','a17','a06','a20','a13','b06') else 'early'
                    cue=CUES.get(code,mod['goal']+'。')
                    if code=='p02':
                        cue='坐稳踩三十五秒，马上换轻档提速十五秒。膝盖不舒服就降低阻力，回到自然踏频。'
                    if code=='p01':
                        cue='加速四十秒，回落二十秒。回落时继续发力，组间轻松骑。'
                extra=m*60-sum(t['seconds'] for t in warm+body+cool)
                assert extra>=0,(pid,w,extra)
                fill=endurance(extra,p)
                steps=warm+(fill+body if place=='late' else body+fill)+cool
                d=make_day(i,title,steps,'skill' if code in ('b01','b11','a12') and not custom else 'focus')
                d.update(module=('WT-'+str(goal) if custom else code),sourceWeek=stage+1,
                         workStart=sum(t['seconds'] for t in warm)+(extra if place=='late' else 0),
                         workSeconds=sum(t['seconds'] for t in body),cue=cue)
            else:
                steps=parts('5:48')+endurance(m*60-600,p)+parts('5:46')
                d=make_day(i,title,steps,'recovery' if p==50 else 'endurance')
                d['cue']='今天骑到能轻松聊天的程度，最后五分钟放慢。' if stage!=3 else '这周把时间留给恢复，轻松转腿，看看同样的功率是不是比之前更从容。'
                if level==2 and goal==0 and stage!=3 and i in (3,4):
                    d['cue']='这是连续长骑的第'+('二' if i==3 else '三')+'天。上坡也别抢，尽量让最后一小时和第一小时一样稳。'
            days.append(d)
        weeks.append(dict(week=w,phase=PHASE[index],days=days,seconds=sum(d['seconds'] for d in days),
                          plannedTss=round(sum(d['plannedTss'] for d in days),1)))
    return dict(id=pid,name=LEVELS[level]+' · '+GOALS[goal],category=GOALS[goal],level=LEVELS[level],
                eligibility=ENTRY[level],goal=aim,rider=rider,role=role,schemaVersion=2,weeks=weeks,evidence=list(sources.values()))

def compile_follow():
    index=[]
    payload=[]
    doc=[(OUT/'guide.md').read_text()]
    catalog=[]
    for l,level in enumerate(LEVELS):
        doc+=['## '+level,'',ENTRY[l],'','| 课程 | 首周至最高周时长 | 各周预计 TSS | 文件 |','|---|---|---|---|']
        for g in range(5):
            p=compose(l,g)
            pid=p['id']
            save(OUT/(pid+'.json'),p)
            archive=OUT/(pid+'.zip')
            export(p,archive)
            summary={k:v for k,v in p.items() if k not in ('weeks','evidence')}
            summary.update(data=pid+'.json',download=pid+'.zip',weeklyTss=[round(w['plannedTss']) for w in p['weeks']],
                           weeklySeconds=[w['seconds'] for w in p['weeks']])
            index.append(summary)
            catalog.append(dict(id=pid,name=p['name'],level=['basic','advanced','professional'][l],levelZh=level,
                         sourceKind='公开资料改编',category=p['category'],weeks=8,firstSeconds=p['weeks'][0]['seconds'],
                         peakSeconds=max(summary['weeklySeconds']),peakTss=max(summary['weeklyTss']),
                         trainingDays=sum(d['seconds']>0 for w in p['weeks'] for d in w['days']),
                         guide='follow/'+pid+'.md',data='follow/'+pid+'.json',download='follow/'+pid+'.zip'))
            slug='https://github.com/qingxianaaa/cycling-training-library/blob/main/follow/'
            doc.append(f"| [{p['category']}]({slug}{pid}.md) | {fmt(summary['weeklySeconds'][0])} – {fmt(max(summary['weeklySeconds']))} | "+' · '.join(map(str,summary['weeklyTss']))+f" | [ZIP]({slug.replace('/blob/','/raw/')}{pid}.zip) |")
            page=['# '+p['name']+(' · '+p['rider'] if p['rider'] else ''),'',p['goal'],'',p['eligibility'],'',
                  f'[下载八周训练包]({pid}.zip) · [返回课程目录](README.md)','',
                  '周一休息。周二和周六的重点练习写在周表下方。第 4 周和第 8 周把节奏放慢，轻松骑完即可。','',
                  '| 周 | 周二 | 周三 | 周四 | 周五 | 周六 | 周日 | TSS |','|---|---|---|---|---|---|---|---:|']
            cues=[]
            with zipfile.ZipFile(archive) as z:
                for w in p['weeks']:
                    page.append(f"| {w['week']} | "+' | '.join(d['name']+' '+fmt(d['seconds']) if d['seconds'] else '休息' for d in w['days'][1:])+f" | {round(w['plannedTss'])} |")
                    for d in w['days']:
                        if d['seconds']:
                            if 'module' in d:
                                cues.append(f"**第 {w['week']} 周 · {d['weekday']} · {d['name']}**　骑到 {fmt(d['workStart'])} 开始主练。{d['cue']}")
                                cues.append('')
                            key=f"GY-{pid}-W{w['week']:02d}-D{d['day']}"
                            d['key']=key
                            for ext in ('fit','zwo'):
                                d[ext]=base64.b64encode(z.read(f"{ext.upper()}/W{w['week']:02d}/{key}.{ext}")).decode()
            page+=['','## 重点课怎么骑','']+cues+['<details><summary>训练方法与出处</summary>','']
            page+=[f"- [{e['title']}]({e['url']})　{e['note']}" for e in p['evidence']]
            page+=['','</details>','']
            save(OUT/(pid+'.md'),'\n'.join(page))
            payload.append(p)
        doc.append('')
    doc+=['[训练方法与数据校验](https://github.com/qingxianaaa/cycling-training-library/blob/main/VERIFICATION.md) · [旧版归档](https://github.com/qingxianaaa/cycling-training-library/blob/main/courses/ARCHIVE.md)','']
    save(ROOT/'catalog.json',dict(schemaVersion=1,plans=catalog))
    save(OUT/'index.json',index)
    save(OUT/'README.md','\n'.join(doc))
    home=(OUT/'guide.md').read_text().split('职业课按')[0]
    for g in range(5):
        line=next(row for row in home.splitlines() if row.startswith('| '+GOALS[g]+' |'))
        cells=line.split('|')
        for l in range(3):
            cells[l+2]=f" [{cells[l+2].strip()}](follow/plan-{l+1}{g+1}.md) "
        home=home.replace(line,'|'.join(cells))
    home+='点击表格中的课程就能查看周表和下载训练包。职业课根据车手和教练公开分享的训练方法编排。\n\n'
    for l in range(3):
        times=index[l*5]['weeklySeconds']
        home+=f"- **{LEVELS[l]}**　{ENTRY[l]}首周 {fmt(times[0])}，最高周 {fmt(max(times))}。\n"
    save(ROOT/'README.md',home+'\n[训练文件与数据校验](VERIFICATION.md) · [旧版归档](courses/ARCHIVE.md)\n')
    save(OUT/'ride.html',(OUT/'template.html').read_text().replace('/*DATA*/',json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')))

if __name__=='__main__':
    compile_follow()
