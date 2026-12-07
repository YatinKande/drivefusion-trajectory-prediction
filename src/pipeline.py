"""Grouped holdout forecasting and causal filtering; no vehicle IDs as model features."""
import argparse,json,time,platform
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
from sklearn.model_selection import GroupShuffleSplit
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

DT=.1; HISTORY=10; HORIZON=10

def kalman(z, sigma=.25):
    """Causal 2D constant-velocity Kalman filter, state x,y,vx,vy."""
    F=np.eye(4); F[0,2]=F[1,3]=DT; H=np.eye(4)[:2]; R=np.eye(2)*sigma**2
    G=np.vstack((np.eye(2)*DT**2/2,np.eye(2)*DT)); Q=G@G.T*2**2
    s=np.r_[z[0],0.,0.]; P=np.diag([sigma**2,sigma**2,25.,25.]); out=[s[:2].copy()]
    for m in z[1:]:
        s=F@s; P=F@P@F.T+Q; K=np.linalg.solve(H@P@H.T+R,H@P).T
        s=s+K@(m-H@s); J=np.eye(4)-K@H; P=J@P@J.T+K@R@K.T; out.append(s[:2].copy())
    return np.array(out)

def windows(df, stride=5):
    X=[]; Y=[]; base=[]; groups=[]; origins=[]; hist=[]
    if df.duplicated(['track_id','frame']).any(): raise ValueError('Duplicate track/frame pairs')
    for tid,g in df.sort_values('frame').groupby('track_id'):
        p=g[['x_m','y_m']].to_numpy(float); f=g.frame.to_numpy()
        for start in range(0,len(p)-HISTORY-HORIZON+1,stride):
            end=start+HISTORY; stop=end+HORIZON
            if not np.all(np.diff(f[start:stop])==1): continue
            h=p[start:end]; origin=h[-1]; rel=h-origin; v=(h[-1]-h[-5])/(4*DT)
            vprev=(h[-5]-h[0])/(5*DT); acc=(v-vprev)/(.45)
            X.append(np.r_[rel.ravel(),v,acc]); Y.append(p[end:stop]-origin)
            base.append(np.arange(1,HORIZON+1)[:,None]*DT*v); groups.append(tid); origins.append(origin); hist.append(rel)
    if len(X)==0: raise ValueError('No contiguous 20-frame windows')
    return tuple(map(np.asarray,(X,Y,base,groups,origins,hist)))

def metrics(y,p):
    e=np.linalg.norm(y-p,axis=2); return {'ade_m':float(e.mean()),'fde_m':float(e[:,-1].mean()),'p95_fde_m':float(np.percentile(e[:,-1],95))}

def run(input_path,out,synthetic=False):
    df=pd.read_csv(input_path); out=Path(out); out.mkdir(parents=True,exist_ok=True)
    df=df.dropna(subset=['track_id','frame','x_m','y_m']); df=df[np.isfinite(df[['frame','x_m','y_m']]).all(axis=1)]
    X,y,cv,groups,orig,hist=windows(df); train,test=next(GroupShuffleSplit(n_splits=1,test_size=.25,random_state=42).split(X,y,groups))
    assert not set(groups[train])&set(groups[test]); predictions={'Constant velocity':cv[test]}; timings={}
    for name,model in [('Ridge regression',make_pipeline(StandardScaler(),Ridge(alpha=1))),('Random forest',RandomForestRegressor(n_estimators=80,max_depth=12,min_samples_leaf=3,random_state=42,n_jobs=2))]:
        model.fit(X[train],y[train].reshape(len(train),-1)); t=time.perf_counter(); pred=model.predict(X[test]); timings[name]=(time.perf_counter()-t)*1000/len(test); predictions[name]=pred.reshape(-1,HORIZON,2)
    scores={k:metrics(y[test],p) for k,p in predictions.items()}; best=min(scores,key=lambda k:scores[k]['ade_m'])
    m={'dataset':'synthetic' if synthetic else 'user-supplied normalized data (provenance external)','rows':len(df),'tracks':int(df.track_id.nunique()),'train_windows':len(train),'test_windows':len(test),'train_tracks':len(set(groups[train])),'test_tracks':len(set(groups[test])),'history_seconds':.9,'forecast_seconds':1.,'models':scores,'lowest_test_ade_model':best,'batch_prediction_ms_per_window':timings,'environment':{'python':platform.python_version(),'sklearn':sklearn.__version__,'numpy':np.__version__}}
    # Predictions for independently recomputing FDE; this selection is for visualization, not model tuning.
    records=[]
    for k,p in predictions.items():
        for i,idx in enumerate(test):
            for j in range(HORIZON): records.append([k,str(groups[idx]),int(idx),j+1,*y[idx,j],*p[i,j]])
    pd.DataFrame(records,columns=['model','track_id','window_id','step','true_dx','true_dy','pred_dx','pred_dy']).to_csv(out/'predictions.csv',index=False)
    plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white'})
    fig,ax=plt.subplots(figsize=(8,4.5)); names=list(scores); a=np.arange(len(names)); ax.bar(a-.18,[scores[n]['ade_m'] for n in names],.36,label='ADE',color='#277d9b'); ax.bar(a+.18,[scores[n]['fde_m'] for n in names],.36,label='FDE',color='#e29a52'); ax.set_xticks(a,names); ax.set_ylabel('Error (m) — lower is better'); ax.legend(frameon=False); ax.set_title(('Synthetic' if synthetic else 'External data')+' | Held-out vehicle trajectory forecasting'); fig.tight_layout(); fig.savefig(out/'model_comparison.png',dpi=160); plt.close(fig)
    # Choose first test window with highest absolute lateral target displacement, explicitly illustrative.
    i=int(np.argmax(abs(y[test,-1,0]))); idx=test[i]; fig,ax=plt.subplots(figsize=(7,5)); ax.plot(hist[idx,:,0],hist[idx,:,1],'o-',label='Observed history',color='#334155'); ax.plot(np.r_[0,y[idx,:,0]],np.r_[0,y[idx,:,1]],'o-',label='Reference future',color='#15803d');
    for k,p in predictions.items(): ax.plot(np.r_[0,p[i,:,0]],np.r_[0,p[i,:,1]],'--',label=k)
    ax.set(xlabel='Lateral displacement (m)',ylabel='Longitudinal displacement (m)',title=('Synthetic' if synthetic else 'External data')+' | Illustrative held-out forecast'); ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(out/'trajectory_forecast.png',dpi=160); plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4.5));
    for k,p in predictions.items(): ax.plot(np.arange(1,11)*DT,np.linalg.norm(y[test]-p,axis=2).mean(axis=0),'o-',label=k)
    ax.set(xlabel='Forecast horizon (seconds)',ylabel='Mean displacement error (m)',title=('Synthetic' if synthetic else 'External data')+' | Error by forecast horizon'); ax.legend(); fig.tight_layout(); fig.savefig(out/'horizon_error.png',dpi=160); plt.close(fig)
    if synthetic:
        rng=np.random.default_rng(7); raw=[]; filt=[]; example=None
        for tid,g in df[df.track_id.isin(set(groups[test]))].groupby('track_id'):
            p=g.sort_values('frame')[['x_m','y_m']].to_numpy(); z=p+rng.normal(0,.25,p.shape); s=kalman(z); raw.extend(np.linalg.norm(z[10:]-p[10:],axis=1)**2); filt.extend(np.linalg.norm(s[10:]-p[10:],axis=1)**2)
            if example is None: example=(p,z,s)
        m['synthetic_noise_filter']={'noise_std_m_per_axis':.25,'warmup_frames':10,'raw_position_rmse_m':float(np.sqrt(np.mean(raw))),'filtered_position_rmse_m':float(np.sqrt(np.mean(filt)))}
        p,z,s=example; fig,ax=plt.subplots(figsize=(8,4.5)); ax.plot(np.arange(len(p))*DT,z[:,0],'.',alpha=.4,label='Noisy measurement'); ax.plot(np.arange(len(p))*DT,p[:,0],label='Reference'); ax.plot(np.arange(len(p))*DT,s[:,0],label='Causal Kalman estimate'); ax.set(xlabel='Time (s)',ylabel='Lateral position (m)',title='Synthetic sensor-noise experiment'); ax.legend(); fig.tight_layout(); fig.savefig(out/'kalman_filter.png',dpi=160); plt.close(fig)
    (out/'metrics.json').write_text(json.dumps(m,indent=2)+'\n'); print(json.dumps(m,indent=2)); return m

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--input',default='data/synthetic_trajectories.csv'); p.add_argument('--out',default='results'); p.add_argument('--synthetic',action='store_true',help='enable synthetic-only noise experiment'); a=p.parse_args(); run(a.input,a.out,a.synthetic or a.input=='data/synthetic_trajectories.csv')
