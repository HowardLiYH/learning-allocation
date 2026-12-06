"""Tutorial audit: fixed arithmetic/finite differences only. Never calls fit/commit/run."""
import sys, json, hashlib, importlib, math
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
WORK = ROOT.parent
sys.path[:0] = [str(WORK/'GAUSE-reconciled-pilot'), str(WORK/'financial-risk-control'), str(ROOT)]
checks = []
def check(name, ok, **details):
    checks.append(dict(name=name, passed=bool(ok), **details))
    assert ok, checks[-1]
def finite_difference(fn, x, eps=1e-6):
    out = np.empty_like(x)
    for i in range(x.size):
        xp=x.copy(); xm=x.copy(); xp[i]+=eps; xm[i]-=eps
        out[i]=(fn(xp)-fn(xm))/(2*eps)
    return out

lock=json.loads((ROOT/'output/research-source-lock.json').read_text())
for name, item in lock.items():
    if isinstance(item, dict):
        actual=hashlib.sha256(Path(item['path']).read_bytes()).hexdigest()
        check('Locked source unchanged: '+name, actual==item['sha256'], sha256=actual)

from research.adaptive_modular_gause_stage5a.environment import Environment
q0=np.array([1,1,0,0,0,0,0])/np.sqrt(2)
q1=np.array([1,-1,0,0,0,0,0])/np.sqrt(2)
Q=np.column_stack([q0,q1,np.eye(7)[:,2:5]])
z=np.array([[.6,.2,-.4,.3,.5,-.1,.7]])
env=Environment(123)
check('Actual QR generator gives orthonormal directions', np.allclose(env.directions@env.directions.T,np.eye(5)))
env.directions=Q.T.copy()  # Explicit illustrative fixture; no dataset or experiment.
h=env.components(z)[0]; b=env.means(z)[0,1]
check('Actual generator reproduces the worked sample', abs(b-1.2161978138704437)<1e-12,
      components=h.tolist(), noiseless_B=float(b), noisy_y=float(b+.03))
norm=math.sqrt((1-math.exp(-4.5))/2)
check('Sine variance normalization displayed rounding', abs(norm-.703168)<.0000005, denominator=norm)

from research.adaptive_modular_gause_stage7a_execution import model as a
from research.adaptive_modular_gause_stage7b_execution import model as g
rng=np.random.default_rng(20261206)
x=rng.normal(size=(5,12)); y=np.array([.2,-.3,.1,.6,-.2])
for arch in ['A','B','C','D','E','F']:
    theta=a.initialize(123,arch)
    active=tuple(range(len(a.WIDTHS[arch])))
    analytic=a.expand(a.gradient(theta,arch,x,y,0,active=active),arch,active)
    numeric=finite_difference(lambda p:np.mean((a.path(p,arch,x,0)-y)**2),theta)
    err=float(np.max(np.abs(analytic-numeric)))
    check('Actual '+arch+' complete-path MSE gradient',err<1e-8,max_abs_error=err,parameters=len(theta))

theta=g.initialize(123,'G')
# Deterministic, well-separated logits; hard membership is locally constant.
theta[392:440]=0; theta[440:444]=[.4,.15,-.3,-.6]
analytic=g.routed_gradient(theta,x,y)
numeric=finite_difference(lambda p:np.mean((g.routed(p,x)-y)**2),theta)
err=float(np.max(np.abs(analytic-numeric)))
check('Actual G selected-softmax/expert gradients away from top-k boundaries',err<1e-8,
      max_abs_error=err,parameters=len(theta),hard_membership_derivative_claimed=False)
check('Actual G inactive expert gradients are zero', np.all(analytic[196:392]==0))
check('Actual H and G parameter budgets', len(g.initialize(123,'H'))==392 and len(theta)==444)

from trading_agents.v2.moe_research.model import CorrectionModel
cfg=json.loads((WORK/'financial-risk-control/configs/v2/mr_frozen.json').read_text())
model=CorrectionModel('MR-S',cfg,123)
xx=rng.normal(size=(5,3)); c=rng.normal(size=(5,9))
base=np.array([.0004,.0005,.0003,.0006,.0002]); target=np.array([.0007,.0002,.0004,.0001,.0005])
loss,grads,clips=model.loss_gradient(xx,c,base,target)
for name,p in model.blocks.items():
    saved=p.value.copy(); flat=saved.ravel().copy()
    def objective(v):
        p.value[:]=v.reshape(saved.shape)
        return model.loss_gradient(xx,c,base,target)[0]
    numeric=finite_difference(objective,flat)
    p.value[:]=saved
    err=float(np.max(np.abs(grads[name].ravel()-numeric)))
    check('Actual financial QLIKE+tanh+ridge gradient: '+name,err<1e-8,max_abs_error=err)
check('Actual financial correction parameter counts',model.parameter_count==42 and CorrectionModel('B4',cfg,123).parameter_count==43)

tau=.1/math.sqrt(365)
from trading_agents.v2.cross_asset.xpr.risk import covariance
for rho,expected in [(0,.0002),(.5,.0003)]:
    sigma=covariance([.0004,.0004],[[1,rho],[rho,1]])
    weights=np.array([.5,.5]); value=weights@sigma@weights
    check('Actual covariance worked example rho='+str(rho),abs(value-expected)<1e-15,variance=float(value))
scale=tau/math.sqrt(.0004)
check('Risk exposure worked example',abs(scale-.2617119612951069)<1e-14,scale=scale,each_asset=scale/3)
# Two-outcome fixed example of the expected decision-loss minimizer.
outcomes=np.array([.0001,.0009]); probs=np.array([.5,.5])
estar=float(probs@np.sqrt(outcomes)); ey=float(probs@outcomes)
sstar=tau*estar/ey
derivative=2*sstar*ey/tau**2-2*estar/tau
check('Expected unconstrained decision-loss optimum',abs(derivative)<1e-12,
      s_star=sstar,implied_variance=(ey/estar)**2,mean_variance=ey)
ratio=np.geomspace(.001,100,1000)
ql=ratio-np.log(ratio)-1; dec=(np.sqrt(ratio)-1)**2
check('QLIKE versus uncapped decision-loss identity',np.allclose(ql-dec,2*(np.sqrt(ratio)-1-np.log(np.sqrt(ratio)))) and np.all(ql-dec>=0))

import verify_media
media=[verify_media.verify(n) for n in ['learning','finance']]
payload=dict(scope='Deterministic code/arithmetic and media-structure review; no training, fitting, committed updates or new research runs.',checks=checks,media=media)
(OUT/'code-and-math-checks.json').write_text(json.dumps(payload,indent=2)+'\n')
print(json.dumps(dict(passed=len(checks),all_passed=all(c['passed'] for c in checks),media=media),indent=2))
