from flask import Flask,render_template,jsonify,request
from pathlib import Path
import json,os,time,tempfile,requests,urllib3,ipaddress,threading
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
B=Path(__file__).parent; C=json.loads((B/'config.json').read_text()); S=B/C.get('services_file','services.json'); DATA=Path('/var/lib/homelab-dashboard'); app=Flask(__name__); cache={}; lock=threading.Lock()
def read(p,d=None):
 try:return json.loads(Path(p).read_text())
 except:return {} if d is None else d
def status():
 d=read(os.getenv('COLLECTOR_FILE',C.get('collector_file','/var/lib/homelab-dashboard/status.json')),{});d['collector_age_seconds']=round(time.time()-d.get('timestamp',0),1);d['collector_ok']=d['collector_age_seconds']<35;return d
def client_ip():
 # X-Forwarded-For is honored only when the request came through localhost proxy.
 remote=request.remote_addr or ''
 if remote in ('127.0.0.1','::1') and request.headers.get('X-Forwarded-For'): return request.headers['X-Forwarded-For'].split(',')[0].strip()
 return remote
def pageview():
 p=DATA/'pageviews.json';DATA.mkdir(parents=True,exist_ok=True)
 with lock:
  d=read(p,{'total':0});d['total']=int(d.get('total',0))+1;d['updated_at']=time.time();tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(d));os.replace(tmp,p);return d['total']
def probe(x):
 if not x.get('enabled',True):return {**x,'state':'disabled'}
 if not x.get('url') or x.get('check') is False:return {**x,'state':'internal'}
 try:
  t=time.time();r=requests.get(x['url'],timeout=2.5,verify=x.get('verify_tls',True),allow_redirects=True);return {**x,'state':'online' if r.status_code<500 else 'offline','latency_ms':round((time.time()-t)*1000),'http_status':r.status_code}
 except Exception as e:return {**x,'state':'offline','error':str(e)[:100]}
@app.get('/')
def index():return render_template('index.html',cfg=C)
@app.get('/api/status')
def api_status():return jsonify(status())
@app.get('/api/services')
def api_services():
 d=read(S,{'groups':[],'services':[]});d['services']=[probe(x) for x in d.get('services',[])];return jsonify(d)
@app.route('/api/services/config',methods=['GET','PUT'])
def service_config():
 if request.method=='GET':return jsonify(read(S,{}))
 d=request.get_json(silent=True)
 if not isinstance(d,dict) or not isinstance(d.get('services'),list):return jsonify(error='JSON inválido'),400
 fd,tmp=tempfile.mkstemp(dir=B,prefix='services.',suffix='.tmp');
 with os.fdopen(fd,'w') as f:json.dump(d,f,ensure_ascii=False,indent=2)
 os.replace(tmp,S);return jsonify(ok=True)
CITIES=[('sao-paulo','São Paulo','Brasil',-23.5505,-46.6333,True),('mairipora','Mairiporã','Brasil',-23.3186,-46.5867,False),('campina-grande','Campina Grande','Brasil',-7.2307,-35.8817,False),('indaiatuba','Indaiatuba','Brasil',-23.0903,-47.2181,False),('paris','Paris','França',48.8566,2.3522,False),('madrid','Madrid','Espanha',40.4168,-3.7038,False),('montreal','Montreal','Canadá',45.5019,-73.5674,False),('nova-iorque','Nova Iorque','Estados Unidos',40.7128,-74.0060,False),('rio','Rio de Janeiro','Brasil',-22.9068,-43.1729,False)]
def weather(c):
 key='w'+c[0]
 if key in cache and time.time()-cache[key][0]<600:return cache[key][1]
 city={'id':c[0],'name':c[1],'country':c[2],'lat':c[3],'lon':c[4],'primary':c[5]};p={'latitude':c[3],'longitude':c[4],'timezone':'auto','current':'temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,cloud_cover,surface_pressure,wind_speed_10m,wind_gusts_10m','daily':'weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max','forecast_days':7}
 try:d=requests.get('https://api.open-meteo.com/v1/forecast',params=p,timeout=8).json()
 except Exception as e:d={'error':str(e)}
 d['city']=city;cache[key]=(time.time(),d);return d
@app.get('/api/weather/all')
def weather_all():return jsonify([weather(c) for c in CITIES])
@app.get('/api/market')
def market():
 if 'market' in cache and time.time()-cache['market'][0]<900:return jsonify(cache['market'][1])
 out={'rates':{},'updated_at':time.time(),'sources':[]}
 try:
  d=requests.get('https://api.frankfurter.dev/v1/latest',params={'base':'BRL','symbols':'USD,EUR,CAD,GBP'},timeout=8).json();out['rates']={k:round(1/v,4) for k,v in d.get('rates',{}).items() if v};out['date']=d.get('date');out['sources'].append('Frankfurter')
 except Exception as e:out['fiat_error']=str(e)
 try:
  d=requests.get('https://api.coingecko.com/api/v3/simple/price',params={'ids':'bitcoin','vs_currencies':'brl','include_24hr_change':'true'},timeout=8).json();out['rates']['BTC']=d['bitcoin']['brl'];out['btc_change_24h']=d['bitcoin'].get('brl_24h_change');out['sources'].append('CoinGecko')
 except Exception as e:out['btc_error']=str(e)
 cache['market']=(time.time(),out);return jsonify(out)
@app.get('/api/visitor')
def visitor():
 ip=client_ip();geo={'ip':ip,'city':'Rede local','country':'Brasil','region':'LAN','private':True}
 try:
  obj=ipaddress.ip_address(ip);private=obj.is_private or obj.is_loopback
 except:private=True
 if not private:
  try:
   g=requests.get('https://ipwho.is/'+ip,timeout=6).json()
   if g.get('success',True):geo.update(city=g.get('city') or 'Não disponível',country=g.get('country') or 'Não disponível',region=g.get('region') or '',private=False,isp=(g.get('connection') or {}).get('isp'))
  except:pass
 geo.update(pageviews=pageview(),server_time=time.time(),user_agent=request.headers.get('User-Agent',''));return jsonify(geo)
@app.get('/health')
def health():return jsonify(ok=True)
if __name__=='__main__':app.run(host='0.0.0.0',port=int(os.getenv('PORT','8090')))
