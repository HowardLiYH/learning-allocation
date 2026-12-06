from pathlib import Path
import math,json,sys,hashlib
import numpy as np
OUT=Path(__file__).resolve().parent;ROOT=OUT.parent;WORK=ROOT.parent
sys.path.insert(0,str(WORK/'GAUSE-reconciled-pilot'))
from research.adaptive_modular_gause_stage5c.allocator import assignment
records=[]
def test(name,ok,**details):
 assert bool(ok),(name,details)
 records.append(dict(check=name,passed=True,**details))
loss=np.array([[.1,.2,.3,.9],[.8,.7,.6,.1]]);old=np.array([0,0,1,1])
for policy,want,cost in [('balanced',[0,0,1,1],.25),('nonempty',[0,0,0,1],.2)]:
 owner,objectives=assignment(loss,old,[0,1],.1,policy)
 test('Actual '+policy+' assignment example',list(owner)==want and abs(min(objectives)-cost)<1e-12,owner=owner.tolist(),minimum=float(min(objectives)))
ema=.8*np.array([.5,.35])+.2*np.array([.2,.1]);cost=ema+np.array([0,.1])
test('EMA and local switching example',np.allclose(ema,[.44,.3]) and np.allclose(cost,[.44,.4]) and np.argmin(cost)==1)
p=np.array([.01,.03,.04]);reject=[]
for i,value in enumerate(p):
 if value>.05/(3-i):break
 reject.append(i)
test('Holm stopping example',reject==[0])
last=.0004;week=(last+6*.0001)/7;month=(last+6*.0001+23*.0002)/30
test('Overlapping HAR averages',abs(week-.000142857142857)<1e-14 and abs(month-.000186666666667)<1e-14,week=week,month=month)
test('Training-only standardization example',(-8-(-9))/.5==2)
m=-8.3+np.array([.2,.1,-.1])@np.array([2,0,1]);smear=(np.exp(np.log(2))+np.exp(-np.log(2)))/2
forecast=np.exp(m)*smear
test('HAR coefficients and smearing example',abs(m+8)<1e-12 and smear==1.25 and abs(forecast-.00041933)<.000000005,m=m,smear=smear,forecast=forecast)
logits=np.log([6.,3.,1.]);exp=np.exp(logits-logits.max());weights=exp/exp.sum()
test('Numerically stable softmax example',np.allclose(weights,[.6,.3,.1]))
tau=.1/np.sqrt(365);y=np.array([.0001,.0009]);ey=y.mean();es=np.sqrt(y).mean();sstar=tau*es/ey;splug=tau/np.sqrt(ey)
loss=lambda s:float(np.mean((s*np.sqrt(y)/tau-1)**2))
test('Expected-loss two-outcome example',abs(sstar-.209370)<.0000005 and abs(splug-.234082)<.0000005 and abs(loss(sstar)-.2)<1e-12 and abs(loss(splug)-.211146)<.0000005,sstar=sstar,splug=splug,loss_star=loss(sstar),loss_plug=loss(splug))
q0=np.array([1,1])/np.sqrt(2);q1=np.array([1,-1])/np.sqrt(2);z=np.array([.6,.2])
test('Corrected diagram directions and projection feet',abs(q0@q1)<1e-14 and np.allclose((q0@z)*q0,[.4,.4]) and np.allclose((q1@z)*q1,[.2,-.2]))
g=np.array([-1.,2.]);r=np.array([1.,0.]);projected=g-g@r/(r@r)*r
test('Corrected gradient diagram',np.allclose(projected,[0,2]) and projected@r==0)
test('Numerical sine marker',abs(np.sin(1.5*.8)-.9320)<.00005)
test('Numerical exposure markers',abs(tau/np.sqrt(.0004)-.261712)<.0000005 and abs(tau/np.sqrt(.0016)-.130856)<.0000005)
for rho in [0,.5]:
 a=np.sqrt(1+rho);b=np.sqrt(1-rho);R=np.array([[1,1],[1,-1]])/np.sqrt(2);mat=R@np.diag([a*a,b*b])@R.T
 test('Contour covariance at rho '+str(rho),np.allclose(mat,[[1,rho],[rho,1]]))
for key,item in json.loads((ROOT/'output/research-source-lock.json').read_text()).items():
 if isinstance(item,dict):test('Preserved research source: '+key,hashlib.sha256(Path(item['path']).read_bytes()).hexdigest()==item['sha256'])
(OUT/'worked-example-verification.json').write_text(json.dumps(records,indent=2)+'\n')
print('PASS',len(records),'checks; no research fitting or empirical experiment.')
