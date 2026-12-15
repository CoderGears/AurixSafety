import random, json, os, collections
random.seed(5)
import os
R=os.path.dirname(os.path.abspath(__file__)); os.makedirs(R+'/traces',exist_ok=True)
DUR=3_000_000; DT=10
def grp(us):  # Tracealyzer style: dots as thousands separators
    s=f"{us:,}".replace(',','.'); return s
prio={'Comm':24,'Logger':16,'Diag':8,'TmrSvc':40,'IDLE':0,'Can0Rx_Handler':100}
tasks=['Comm','Logger','Diag','TmrSvc']
log=[]; ev=lambda t,a,x: log.append((t,a,x))
ev(0,'','=== Trace Start ===')
ev(0,'core0_main','Context switch on CPU 0 to core0_main')
ev(0,'core1_main','Context switch on CPU 1 to core1_main')
ev(0,'core2_main','Context switch on CPU 2 to core2_main')
t0=100
for n in ['IDLE']+tasks: ev(t0,'main',f'xTaskCreate({n}, {prio[n]})'); t0+=60
ev(t0,'core0_main','xSemaphoreCreateBinary(mtx_bus)'); ev(t0+20,'core0_main','xSemaphoreCreateMutex(mtx_cfg)'); ev(t0+40,'core0_main','xQueueCreate(q_can)')
START=2000
# job spec generators: list of segments
def jitter(x,j=0.08): return int(x*(1+random.uniform(-j,j)))
def control_job(): return [('run',jitter(60)),('lock',),('run',jitter(250)),('unlock',),('run',jitter(70))]
def comm_job(burst): return [('run',3200 if burst else 150),('lock',),('run',120),('unlock',),('run',130)] if not burst else [('run',3200)]
def logger_job(): return [('run',200),('lock',),('run',1800),('sleep',5000),('run',600),('unlock',),('run',100)]
def diag_job(): return [('run',jitter(800))]
def ui_job(): return [('run',jitter(300))]
def tmr_job(): return [('run',300),('lock',),('run',1500),('sleep',2000),('unlock',),('sleep',10000),('run',20)]
acts=[]  # (time, task, jobfn)
for k in range(0,DUR//20000): acts.append((START+2300+k*20000,'Comm',lambda: comm_job(False)))
for k in range(0,DUR//100000):
    acts.append((START+3000+k*100000,'Logger',logger_job))
    acts.append((START+10000+k*100000,'Comm',lambda: comm_job(True)))
for k in range(0,DUR//500000): acts.append((START+120000+k*500000,'Diag',diag_job))
for k in range(1,DUR//1000000+1): acts.append((START+k*1000000-1000,'TmrSvc',tmr_job))
acts.sort(key=lambda x:x[0])
# ISRs
isr=[]  # (start,dur,name)
for k in range(0,DUR//7000):
    t=START+k*7000+500; d=jitter(55)
    if t//1000 in (1300,2100,2800) or any(abs(t-x)<7000 and k%1==0 and False for x in []): pass
    isr.append((t,d,'Can0Rx_Handler'))
longs=[START+1_300_500, START+2_100_500, START+2_800_500]
def fixlong(lst):
    out=[]; used=set()
    for (t,d,n) in lst:
        if n=='Can0Rx_Handler':
            for l in longs:
                if l not in used and abs(t-l)<3500: d=10_050; used.add(l); break
        out.append((t,d,n))
    return out
isr=fixlong(isr)
isr.sort()
# simulation
class Job: pass
state={n:[] for n in tasks}   # queue of jobs
cur_job={n:None for n in tasks}
owner=None; waiters=[]
running=None; cur_isr=None
isr_i=0; act_i=0
runs=collections.defaultdict(list)  # name -> list of (start,end) execution fragments
ready_at={}   # (task) -> list of ready times of jobs
resp=collections.defaultdict(list); execs=collections.defaultdict(list)
isr_end=0
def emit_switch(t,n): ev(t,n,f'Context switch on CPU 0 to {n}')
t=START; last=None
frag_start=None
def pick():
    best=None
    for n in tasks:
        j=cur_job[n]
        if j is None and state[n]: j=cur_job[n]=state[n].pop(0)
        if j is None or j.blocked or j.sleep_until>t: continue
        if best is None or prio[n]>prio[best]: best=n
    return best or 'IDLE'
while t<START+DUR+20000:
    # activations
    while act_i<len(acts) and acts[act_i][0]<=t:
        at,n,fn=acts[act_i]; act_i+=1
        j=Job(); j.segs=fn(); j.i=0; j.rem=j.segs[0][1] if j.segs[0][0]=='run' else 0; j.blocked=False; j.sleep_until=0; j.ready=at; j.cpu=0
        state[n].append(j); ev(at,'','Actor Ready: '+n) if False else ev(at,'Control' if n=='Control' else n,'Actor Ready: '+n)
    # ISR
    now_isr=None
    while isr_i<len(isr) and isr[isr_i][0]<=t:
        s,d,nm=isr[isr_i]; isr_i+=1
        isr_end=max(isr_end,t)+d; cur_isr=nm; isr_cur=(nm,t,isr_end)
        ev(t,nm,f'Actor Ready: {nm}')
        if nm=='ADC_ISR': pass
    if t<isr_end and cur_isr:
        who=cur_isr
    else: who=None; cur_isr=None
    # wake sleepers handled in pick via sleep_until
    if who: n=who
    else: n=pick()
    if n!=last:
        if last in tasks and frag_start is not None: runs[last].append((frag_start,t))
        emit_switch(t,n); last=n; frag_start=t
    if n in tasks:
        j=cur_job[n]
        # process zero-duration segments
        while True:
            seg=j.segs[j.i]
            if seg[0]=='lock':
                if owner is None or owner==n:
                    owner=n; ev(t,n,'xSemaphoreTake(mtx_bus)'); j.i+=1
                else:
                    if not j.blocked: ev(t,n,'xSemaphoreTake(mtx_bus)'); j.blocked=True; waiters.append(n); ev(t,n,'[mtx_bus owner] '+owner) if False else None
                    break
            elif seg[0]=='unlock':
                owner=None; ev(t,n,'xSemaphoreGive(mtx_bus)'); j.i+=1
                if waiters:
                    waiters.sort(key=lambda x:-prio[x]); w=waiters.pop(0); owner=w; cur_job[w].blocked=False; cur_job[w].i+=1
            elif seg[0]=='sleep':
                j.sleep_until=t+seg[1]; j.i+=1; ev(t,n,f'vTaskDelay({seg[1]//1000})'); break
            else: break
            if j.i>=len(j.segs): break
        if j.i>=len(j.segs):
            # finished
            resp[n].append(t-j.ready); execs[n].append(j.cpu); cur_job[n]=None
            if n=='Control':
                ev(t,n,f'[Motor setpoint] {1500+int(200*((t//100000)%3))}')
        else:
            seg=j.segs[j.i]
            if seg[0]=='run':
                if j.rem<=0: j.rem=seg[1]
                j.rem-=DT; j.cpu+=DT
                if j.rem<=0: j.i+=1; j.rem=0
                if j.i>=len(j.segs) :
                    resp[n].append(t+DT-j.ready); execs[n].append(j.cpu); cur_job[n]=None
    t+=DT
if last in tasks and frag_start is not None: runs[last].append((frag_start,t))
# state signals & kernel extras
for k,(tt,st) in enumerate([(START+50_000,'Init'),(START+300_000,'Idle'),(START+600_000,'Run'),(START+1_300_000,'Run'),(START+2_000_000,'Run')]):
    pass
ev(START+10,'Comm','Motor state TRANSITION TO Init'); ev(START+300_000,'Comm','Motor state TRANSITION TO Idle'); ev(START+600_000,'Comm','Motor state TRANSITION TO Run')
ev(START+1_300_000,'Comm','Bus state TRANSITION TO Overrun'); ev(START+1_400_000,'Comm','Bus state TRANSITION TO Ok')
ev(START+1_000_300,'TmrSvc','osTimerStart(Heartbeat)') if False else None
for k in range(0,DUR//500000): ev(START+120000+k*500000+200,'Diag','malloc(96)')
for k in range(0,DUR//20000): ev(START+2300+k*20000+5,'Comm',f'[adc_raw] {2000+int(300*((k*7)%11)/10)}') if k%10==0 else None
ev(START+DUR+20000,'','=== Trace End ===')

# ---- core 1 (motor control) and core 2 (safety monitor) ----
END=START+DUR
for k in range(0,DUR//500):
    t_=START+k*500+100
    ev(t_,'GtmTom_Handler','Context switch on CPU 1 to GtmTom_Handler'); ev(t_+14,'core1_main','Context switch on CPU 1 to core1_main')
    if k%200==0: ev(t_,'core1_main','[g_motorSpeed] %d'%(1500+int(200*((k//200)%3))))
for k in range(0,DUR//10000):
    t_=START+k*10000+300
    ev(t_,'core2_main','Context switch on CPU 2 to core2_main'); ev(t_+90,'IDLE','Context switch on CPU 2 to IDLE')
# a lost update on g_faultFlags: core 1 and core 2 read-modify-write at the same time
for dt,cpu,a,val in ((0,'core2','core2_main',0),(3,'core1','GtmTom_Handler',0),(8,'core2','core2_main',2),(9,'core1','GtmTom_Handler',1)):
    ev(START+1_300_000+dt,a,'[g_faultFlags] %d (%s)'%(val,cpu))
ev(START+1_300_040,'core1_main','[g_faultFlags] expected 3, read 1: bit 1 lost')
log.sort(key=lambda e:e[0])
# drop consecutive duplicate context switches
out=[];lastsw=None
for t_,a_,x_ in log:
    if x_.startswith('Context switch'):
        if x_==lastsw: continue
        lastsw=x_
    out.append((t_,a_,x_))
out.append((START+DUR+20100,'','End Of Trace'))
with open(R+'/traces/aurix_events.csv','w',newline='\n') as f:
    for t_,a_,x_ in out: f.write(f'{grp(t_)},{a_},{x_}\n')
print('events',len(out))
# statistics
tot=DUR
def pct(n): return sum(e-s for s,e in runs[n])/tot*100
rows=[]
periods={'Comm':20000,'Logger':100000,'Diag':500000,'TmrSvc':1000000}
stack={'Comm':(1024,410),'Logger':(768,520),'Diag':(512,512),'TmrSvc':(256,150)}
with open(R+'/traces/aurix_statistics.csv','w',newline='\n') as f:
    f.write('Tracealyzer statistics report (demo)\nTrace duration (s),%.1f\n\nTasks\n'%(DUR/1e6))
    f.write('Name,Priority,Instances,CPU Load (%),Execution Time Min (us),Execution Time Avg (us),Execution Time Max (us),Response Time Avg (us),Response Time Max (us),Period (us),Stack Size (bytes),Stack Max Used (bytes)\n')
    for n in tasks:
        e=execs[n]; r=resp[n]
        if not e: continue
        f.write(f"{n},{prio[n]},{len(e)},{pct(n):.1f},{min(e)},{sum(e)//len(e)},{max(e)},{sum(r)//len(r)},{max(r)},{periods[n]},{stack[n][0]},{stack[n][1]}\n")
    busy=sum(pct(n) for n in tasks)+0.0
    f.write(f"IDLE,0,,{max(0,100-busy-0.6):.1f},,,,,,,,\n\nISRs\nName,Instances,CPU Load (%),Execution Time Avg (us),Execution Time Max (us)\n")
    sp=collections.defaultdict(list)
    for q in range(len(out)-1):
        t_,a_,x_=out[q]
        if x_.startswith('Context switch on CPU 0') and a_=='Can0Rx_Handler':
            nxt=[o for o in out[q+1:q+60] if o[2].startswith('Context switch on CPU 0')]
            if nxt: sp[a_].append(nxt[0][0]-t_)
    for nm in ('Can0Rx_Handler',):
        v=sp[nm]; f.write(f"{nm},{len(v)},{sum(v)/tot*100:.1f},{sum(v)//len(v)},{max(v)}\n")
for n in ['Comm','Logger']:
    print(n,'late>5ms',sum(1 for x in resp[n] if x>5000),'of',len(resp[n]))
    r=resp[n]; print(n,'n',len(r),'avg',sum(r)//len(r),'max',max(r),'')
# heap soak: 60s, 12288 heap (OS_DYNAMIC_MEM_SIZE)
with open(R+'/traces/aurix_heap_soak.csv','w',newline='\n') as f:
    f.write('Time (s),Heap Used (bytes),Heap Size (bytes)\n')
    for k in range(0,121):
        ts=k*0.5; used=int(5200+192*ts+random.uniform(-40,40)); f.write(f'{ts:g},{min(used,12288)},12288\n')
# Trace Event JSON (first 250 ms)
te=[{"name":"process_name","ph":"M","pid":1,"tid":0,"args":{"name":"AurixDemo (TC375, core 0)"}}]
tid={n:i+1 for i,n in enumerate(tasks+['Can0Rx_Handler'])}
for n,i in tid.items(): te.append({"name":"thread_name","ph":"M","pid":1,"tid":i,"args":{"name":n}})
for n in tasks:
    for s,e in runs[n]:
        if s-START<250_000:
            te.append({"name":n,"cat":"task","ph":"X","ts":s-START,"dur":e-s,"pid":1,"tid":tid[n]})
            if n=='Control' and e-s>=300:
                a=s-START
                for nm,off,du in (('ReadSensors',0,60),('Control_Step',60,150),('CAN_Send',210,60)): te.append({"name":nm,"ph":"X","ts":a+off,"dur":du,"pid":1,"tid":tid[n]})
for s,d,n in isr:
    if s-START<250_000: te.append({"name":n,"cat":"isr","ph":"X","ts":s-START,"dur":d,"pid":1,"tid":tid[n]})
json.dump({"traceEvents":te,"displayTimeUnit":"us"},open(R+'/traces/aurix_trace_event.json','w'))
print('trace events',len(te))
