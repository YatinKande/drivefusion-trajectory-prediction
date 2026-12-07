"""Generate an explicitly synthetic, seeded 10 Hz trajectory benchmark."""
from pathlib import Path
import numpy as np
import pandas as pd

def generate(n=160, frames=120, seed=42):
    rng=np.random.default_rng(seed); rows=[]; t=np.arange(frames)*.1
    for vid in range(n):
        lane=int(rng.integers(0,3)); v=rng.uniform(8,25); a=rng.uniform(-2,2)
        # Smooth speed variation; some vehicles change lanes.
        phase=rng.uniform(0,2*np.pi); y=rng.uniform(0,200)+v*t+.5*a*t*t+1.2*np.sin(.7*t+phase)
        direction=int(rng.choice([-1,0,1],p=[.27,.46,.27])); direction=0 if not 0<=lane+direction<=2 else direction
        onset=rng.uniform(3,8); x=3.7*lane+3.7*direction/(1+np.exp(-(t-onset)*1.7))+.08*np.sin(1.1*t+phase)
        for f,(xx,yy) in enumerate(zip(x,y)):
            rows.append((f'sim:{vid}',f,xx,yy))
    return pd.DataFrame(rows,columns=['track_id','frame','x_m','y_m'])

if __name__=='__main__':
    p=Path('data/synthetic_trajectories.csv'); p.parent.mkdir(exist_ok=True); generate().to_csv(p,index=False,float_format='%.6f'); print(p)
