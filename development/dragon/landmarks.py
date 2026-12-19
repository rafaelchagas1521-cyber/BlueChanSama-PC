from pathlib import Path
import bpy as b, json, sys, math
from mathutils import Vector as V, Matrix, Quaternion
root=Path(__file__).resolve().parents[1]
local=root/'.local'
out=root/'build'/'dragon'
out.mkdir(parents=True,exist_ok=True)

def skeleton(id):
    bones=json.loads((local/(id+'.json')).read_text())['bones']
    world=[]
    pos={}
    for data in bones:
        q=Quaternion([data['rot'][k] for k in 'WXYZ'])
        v=V([data['pos'][k] for k in 'XYZ'])
        scl=V([data['scale'][k] for k in 'XYZ'])
        m=Matrix.LocRotScale(v,q,scl)
        parent=data['parent']
        world.append(world[parent]@m if parent>=0 else m)
        x,y,z=world[-1].translation
        pos[data['name']]=V((-y,-x,z))
    return bones,world,pos

body='CH_P_EVE_09'
bones,world,pos=skeleton(body)
if __name__=='__main__':
    for name,p in pos.items():
        if not name.startswith('Bip001-R-'):
            print(name, *(round(v,2) for v in p))
