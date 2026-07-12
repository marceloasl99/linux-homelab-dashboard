#!/usr/bin/env python3
import json, time, os, subprocess, shutil, socket
OUT=os.getenv('DASHBOARD_STATUS','/var/lib/homelab-dashboard/status.json')
LXC=os.getenv('LXC_BIN','/usr/sbin/lxc')
DOCKER_LXD=os.getenv('DOCKER_LXD_INSTANCE','x07-Ubuntu-Portainer')

def run(argv,timeout=15):
    return subprocess.run(argv,text=True,capture_output=True,timeout=timeout)
def jout(argv,timeout=15,default=None):
    r=run(argv,timeout)
    if r.returncode: raise RuntimeError((r.stderr or r.stdout).strip())
    return json.loads(r.stdout or 'null')
def mem_host():
    d={}
    for l in open('/proc/meminfo'):
        k,v=l.split(':',1); d[k]=int(v.strip().split()[0])*1024
    return {'total':d['MemTotal'],'available':d['MemAvailable'],'used':d['MemTotal']-d['MemAvailable'],'swap_total':d.get('SwapTotal',0),'swap_used':d.get('SwapTotal',0)-d.get('SwapFree',0)}
def cpu_sample():
    v=list(map(int,open('/proc/stat').readline().split()[1:])); return sum(v),v[3]+v[4]
def disks_host():
    out=[]
    for p in ['/','/boot','/boot/efi','/mnt/hdexterno']:
        if os.path.ismount(p):
            s=shutil.disk_usage(p); out.append({'mount':p,'total':s.total,'used':s.used,'free':s.free,'percent':round(s.used/s.total*100,1)})
    return out
def temperatures():
    out=[]
    for root in ['/sys/class/thermal','/sys/class/hwmon']:
        if not os.path.isdir(root): continue
        for base,_,files in os.walk(root):
            for f in files:
                if not (f=='temp' or (f.startswith('temp') and f.endswith('_input'))): continue
                try:
                    raw=float(open(os.path.join(base,f)).read().strip()); c=raw/1000 if raw>500 else raw
                    label='thermal'
                    for lf in [f.replace('_input','_label'),'type','name']:
                        lp=os.path.join(base,lf)
                        if os.path.isfile(lp): label=open(lp).read().strip(); break
                    if -20<c<150 and not any(x['sensor']==label and x['celsius']==round(c,1) for x in out): out.append({'sensor':label,'celsius':round(c,1)})
                except: pass
    return out

def system_details():
    def text(argv):
        try:
            r=run(argv,8); return r.stdout.strip() if r.returncode==0 else ''
        except:return ''
    cpuinfo={}
    try:
        for line in open('/proc/cpuinfo'):
            if ':' in line:
                k,v=line.split(':',1); cpuinfo.setdefault(k.strip(),v.strip())
    except:pass
    processes=[]
    raw=text(['ps','-eo','pid,ppid,user,stat,pcpu,pmem,rss,vsz,etimes,comm,args','--sort=-pcpu'])
    for line in raw.splitlines()[1:31]:
        parts=line.strip().split(None,10)
        if len(parts)<11:continue
        try:
            processes.append({'pid':int(parts[0]),'ppid':int(parts[1]),'user':parts[2],'state':parts[3],'cpu_percent':float(parts[4]),'memory_percent':float(parts[5]),'rss':int(parts[6])*1024,'vsz':int(parts[7])*1024,'elapsed_seconds':int(parts[8]),'command':parts[9],'args':parts[10][:220]})
        except:pass
    services=[]
    raw=text(['systemctl','list-units','--type=service','--all','--no-legend','--plain'])
    for line in raw.splitlines():
        x=line.split(None,4)
        if len(x)>=4:services.append({'unit':x[0],'load':x[1],'active':x[2],'sub':x[3],'description':x[4] if len(x)>4 else ''})
    failed=[x for x in services if x['active']=='failed']
    return {'cpu_model':cpuinfo.get('model name',''),'cpu_mhz':cpuinfo.get('cpu MHz',''),'vendor':cpuinfo.get('vendor_id',''),'architecture':text(['uname','-m']),'kernel':text(['uname','-r']),'virtualization':text(['systemd-detect-virt']),'boot_time':text(['uptime','-s']),'load':list(os.getloadavg()),'processes_top':processes,'services':services,'services_summary':{'total':len(services),'running':sum(x['sub']=='running' for x in services),'failed':len(failed),'failed_units':[x['unit'] for x in failed]},'logged_users':text(['who']),'ip_forward':text(['sysctl','-n','net.ipv4.ip_forward']),'connections':int(text(['sh','-c','ss -Htan 2>/dev/null | wc -l']) or 0)}

def lxd_collect():
    result={'available':False,'error':None,'summary':{},'server':{},'instances':[]}
    try:
        srv=jout([LXC,'query','/1.0'],10)
        if isinstance(srv,dict) and 'metadata' in srv: srv=srv['metadata']
        env=srv.get('environment',{})
        result['server']={'server_name':env.get('server_name'),'server_version':env.get('server_version'),'kernel':env.get('kernel'),'kernel_version':env.get('kernel_version'),'storage':env.get('storage'),'storage_version':env.get('storage_version'),'driver':env.get('driver'),'driver_version':env.get('driver_version'),'architecture':env.get('server_arch')}
        raw=jout([LXC,'query','/1.0/instances?recursion=2'],25)
        if isinstance(raw,dict) and 'metadata' in raw: raw=raw['metadata']
        if not isinstance(raw,list): raise RuntimeError('Resposta de instancias LXD nao e lista')
        for x in raw:
            name=x.get('name'); status=x.get('status','Unknown'); cfg=x.get('expanded_config',{}) or x.get('config',{})
            item={'name':name,'description':x.get('description',''),'status':status,'type':x.get('type','container'),'architecture':x.get('architecture'),'profiles':x.get('profiles',[]),'created_at':x.get('created_at'),'last_used_at':x.get('last_used_at'),'location':x.get('location'),'ephemeral':x.get('ephemeral',False),'autostart':cfg.get('boot.autostart','false'),'limits':{'cpu':cfg.get('limits.cpu'),'memory':cfg.get('limits.memory'),'processes':cfg.get('limits.processes')},'pid':None,'processes':0,'cpu':{},'memory':{},'disk':{},'network':[],'ipv4':[],'ipv6':[],'snapshots':[],'error':None}
            if status.lower()=='running':
                try:
                    st=jout([LXC,'query',f'/1.0/instances/{name}/state'],12)
                    if isinstance(st,dict) and 'metadata' in st: st=st['metadata']
                    item['pid']=st.get('pid'); item['processes']=st.get('processes',0)
                    cpu=st.get('cpu',{}); m=st.get('memory',{}); root=(st.get('disk',{}) or {}).get('root',{})
                    item['cpu']={'usage_ns':int(cpu.get('usage',0) or 0),'usage_seconds':round(int(cpu.get('usage',0) or 0)/1e9,1)}
                    item['memory']={k:int(m.get(k,0) or 0) for k in ['usage','usage_peak','total','swap_usage','swap_usage_peak']}
                    item['disk']={'usage':int(root.get('usage',0) or 0),'total':int(root.get('total',0) or 0)}
                    for n,v in (st.get('network',{}) or {}).items():
                        ads=v.get('addresses',[]) or []; c=v.get('counters',{}) or {}
                        v4=[a.get('address') for a in ads if a.get('family')=='inet']; v6=[a.get('address') for a in ads if a.get('family')=='inet6']
                        item['ipv4']+=v4; item['ipv6']+=v6
                        item['network'].append({'name':n,'state':v.get('state'),'type':v.get('type'),'host_name':v.get('host_name'),'hwaddr':v.get('hwaddr'),'mtu':v.get('mtu'),'ipv4':v4,'ipv6':v6,'rx_bytes':int(c.get('bytes_received',0) or 0),'tx_bytes':int(c.get('bytes_sent',0) or 0),'rx_packets':int(c.get('packets_received',0) or 0),'tx_packets':int(c.get('packets_sent',0) or 0),'rx_errors':int(c.get('errors_received',0) or 0),'tx_errors':int(c.get('errors_sent',0) or 0)})
                except Exception as e: item['error']=str(e)
            try:
                snaps=jout([LXC,'query',f'/1.0/instances/{name}/snapshots?recursion=1'],10)
                if isinstance(snaps,dict) and 'metadata' in snaps: snaps=snaps['metadata']
                if not isinstance(snaps,list): snaps=[]
                item['snapshots']=[{'name':z.get('name'),'created_at':z.get('created_at'),'stateful':z.get('stateful',False)} for z in snaps if isinstance(z,dict)]
            except: pass
            result['instances'].append(item)
        allx=result['instances']; result['summary']={'total':len(allx),'running':sum(x['status'].lower()=='running' for x in allx),'stopped':sum(x['status'].lower()=='stopped' for x in allx),'frozen':sum(x['status'].lower()=='frozen' for x in allx),'containers':sum(x['type']=='container' for x in allx),'virtual_machines':sum(x['type']=='virtual-machine' for x in allx),'memory_used':sum(x.get('memory',{}).get('usage',0) for x in allx),'processes':sum(x.get('processes',0) for x in allx),'snapshots':sum(len(x.get('snapshots',[])) for x in allx)}
        result['available']=True
    except Exception as e: result['error']=str(e)
    return result

def docker_collect():
    result={'available':False,'error':None,'summary':{},'containers':[]}
    try:
        base=['docker','ps','-a','--no-trunc','--format','{{json .}}']; argv=[LXC,'exec',DOCKER_LXD,'--']+base if DOCKER_LXD else base
        r=run(argv,25)
        if r.returncode: raise RuntimeError((r.stderr or r.stdout).strip())
        for line in r.stdout.splitlines():
            x=json.loads(line); status=x.get('Status',''); low=status.lower()
            health='unhealthy' if '(unhealthy)' in low else 'healthy' if '(healthy)' in low else 'starting' if 'health: starting' in low else None
            result['containers'].append({'id':x.get('ID'),'name':x.get('Names'),'image':x.get('Image'),'state':x.get('State'),'status':status,'health':health,'ports':x.get('Ports'),'created_at':x.get('CreatedAt'),'networks':x.get('Networks'),'mounts':x.get('Mounts'),'labels':x.get('Labels')})
        c=result['containers']; result['summary']={'total':len(c),'running':sum(x['state']=='running' for x in c),'stopped':sum(x['state']!='running' for x in c),'healthy':sum(x['health']=='healthy' for x in c),'unhealthy':sum(x['health']=='unhealthy' for x in c)}; result['available']=True
    except Exception as e: result['error']=str(e)
    return result

def network_host():
    try:
        j=jout(['ip','-j','-s','address','show'],10); out=[]
        for x in j:
            st=x.get('stats64',x.get('stats',{})); out.append({'name':x['ifname'],'state':x.get('operstate'),'mtu':x.get('mtu'),'rx_bytes':st.get('rx',{}).get('bytes',0),'tx_bytes':st.get('tx',{}).get('bytes',0),'addresses':[a.get('local') for a in x.get('addr_info',[]) if a.get('family')=='inet']})
        return out
    except:return []
def collect():
    a=cpu_sample();time.sleep(.5);b=cpu_sample();cpu=round((1-(b[1]-a[1])/(b[0]-a[0]))*100,1) if b[0]>a[0] else 0
    return {'timestamp':time.time(),'hostname':socket.gethostname(),'kernel':subprocess.getoutput('uname -sr'),'os':subprocess.getoutput(". /etc/os-release; echo $PRETTY_NAME"),'uptime_seconds':float(open('/proc/uptime').read().split()[0]),'cpu':{'percent':cpu,'cores':os.cpu_count(),'load':[round(x,2) for x in os.getloadavg()]},'memory':mem_host(),'disks':disks_host(),'temperatures':temperatures(),'lxd':lxd_collect(),'docker':docker_collect(),'network':network_host(),'processes':len([x for x in os.listdir('/proc') if x.isdigit()]),'system':system_details()}
os.makedirs(os.path.dirname(OUT),exist_ok=True)
while True:
    try:
        data=collect(); tmp=OUT+'.tmp'
        with open(tmp,'w') as f: json.dump(data,f)
        os.replace(tmp,OUT)
    except Exception as e: print('collector:',e,flush=True)
    time.sleep(9.5)
