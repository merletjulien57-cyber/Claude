import numpy as np, trimesh
from PIL import Image, ImageDraw

m = trimesh.load('jeton_apercu.stl')
m.apply_translation(-m.centroid)

def view(mesh, el=32, az=25, W=900, H=700, bg=(24,26,30)):
    e, a = np.radians(el), np.radians(az)
    Rz = np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
    Rx = np.array([[1,0,0],[0,np.cos(e),-np.sin(e)],[0,np.sin(e),np.cos(e)]])
    R = Rx @ Rz
    V = mesh.vertices @ R.T
    N = mesh.face_normals @ R.T
    s = 0.80*min(W,H)/max(np.ptp(V[:,0]), np.ptp(V[:,2]))
    px = W/2 + V[:,0]*s
    py = H/2 - V[:,2]*s
    depth = V[mesh.faces][:,:,1].mean(axis=1)
    order = np.argsort(-depth)
    L = np.array([-0.35, -0.75, 0.56]); L /= np.linalg.norm(L)
    img = Image.new('RGB', (W,H), bg); d = ImageDraw.Draw(img)
    base = np.array([255, 196, 60])
    for f in order:
        n = N[f]
        if n[1] > 0.02:       # faces arriere
            continue
        lam = max(0.0, float(n @ L))
        spec = lam**24
        c = np.clip(base*(0.22 + 0.78*lam) + 255*0.55*spec, 0, 255).astype(int)
        tri = mesh.faces[f]
        d.polygon([(px[i], py[i]) for i in tri], fill=tuple(c))
    return img

view(m, 32, 25).save('apercu_3-4.png')
view(m, 90, 0).save('apercu_face.png')
print('ok')
