import numpy as np
import pandas as pd
from src.pipeline import windows, metrics, kalman
from src.simulate import generate
from src.ngsim import convert

def test_constant_velocity():
    t=np.arange(30); d=pd.DataFrame({'track_id':'a','frame':t,'x_m':t*.2,'y_m':t*.5}); x,y,p,g,o,h=windows(d); assert np.allclose(y,p)
def test_no_gaps():
    d=generate(1,25); d=d[d.frame!=12]
    import pytest
    with pytest.raises(ValueError): windows(d)
def test_metric():
    a=np.zeros((2,10,2)); b=a.copy(); b[:,:,0]=3; assert metrics(a,b)['ade_m']==3

def test_kalman_shape():
    z=np.column_stack((np.arange(40)*.2,np.arange(40)*.5)); assert kalman(z).shape==z.shape; assert np.allclose(kalman(z)[0],z[0])
def test_ngsim_conversion():
    d=convert(pd.DataFrame({'Vehicle_ID':[1,1],'Frame_ID':[1,2],'Local_X':[10,11],'Local_Y':[20,21]})); assert np.isclose(d.x_m.iloc[0],3.048)
