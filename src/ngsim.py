"""Convert a locally downloaded official NGSIM CSV to the project schema."""
import argparse
from pathlib import Path
import pandas as pd

def convert(raw):
    d=raw.copy(); d.columns=[c.strip().lower() for c in d.columns]
    required={'vehicle_id','frame_id','local_x','local_y'}
    if not required.issubset(d): raise ValueError(f'Missing NGSIM columns: {required-set(d)}')
    # Vehicle IDs may be reused across sites / time periods. This adapter requires a single recording.
    out=pd.DataFrame({'track_id':'ngsim:'+d.vehicle_id.astype(str),'frame':pd.to_numeric(d.frame_id,errors='coerce'), 'x_m':pd.to_numeric(d.local_x,errors='coerce')*.3048,'y_m':pd.to_numeric(d.local_y,errors='coerce')*.3048})
    out=out.dropna(); out=out[out.frame%1==0]; out.frame=out.frame.astype(int)
    if out.duplicated(['track_id','frame']).any(): raise ValueError('Duplicate track/frame pairs: isolate a single recording before conversion.')
    return out.sort_values(['track_id','frame'])

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--input',required=True); p.add_argument('--output',default='data/ngsim_normalized.csv'); args=p.parse_args()
    d=convert(pd.read_csv(args.input)); Path(args.output).parent.mkdir(parents=True,exist_ok=True); d.to_csv(args.output,index=False); print(f'{len(d)} rows, {d.track_id.nunique()} tracks')
