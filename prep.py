import cv2 as c,numpy as np,glob
a=c.imread(glob.glob('*.tif')[0])
print(a.shape)
c.imwrite('sample.jpg',c.resize(a[2600:5500,16500:19700],(480,435),interpolation=c.INTER_AREA))
for i in range(0,10800,100):
 b=a[i:i+100].astype('f')
 water=(b[:,:,0]>b[:,:,2]+12)
 b[water]=b[water]*[1.55,1.65,1.4]-[149,202,177]
 b[~water]=b[~water]*[1.35,1.44,1.49]-[94,131,138]
 a[i:i+100]=np.roll(np.clip(b,0,255),-5400,axis=1)
np.save('tex',a)
