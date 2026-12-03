"""Rendu z-buffer (numba, sans OpenGL) des STL du jeton.
Usage : python3 render_preview.py  -> apercu_detaille_{face,3-4,profil}.png"""
import numpy as np, trimesh
from numba import njit
from PIL import Image

PIECES = [('_rendu_corps.stl', (0.93, 0.62, 0.13)),   # or
          ('_rendu_lettre.stl', (0.97, 0.97, 0.95))]  # blanc

@njit(cache=True)
def raster(P, Z, C, W, H, zbuf, img):
    for t in range(P.shape[0]):
        x0, y0, x1, y1, x2, y2 = P[t,0,0], P[t,0,1], P[t,1,0], P[t,1,1], P[t,2,0], P[t,2,1]
        area = (x1-x0)*(y2-y0) - (x2-x0)*(y1-y0)
        if abs(area) < 1e-12:
            continue
        xmin = max(int(min(x0, x1, x2)), 0); xmax = min(int(max(x0, x1, x2)) + 1, W-1)
        ymin = max(int(min(y0, y1, y2)), 0); ymax = min(int(max(y0, y1, y2)) + 1, H-1)
        for y in range(ymin, ymax+1):
            for x in range(xmin, xmax+1):
                px, py = x + 0.5, y + 0.5
                w0 = ((x1-px)*(y2-py) - (x2-px)*(y1-py)) / area
                w1 = ((x2-px)*(y0-py) - (x0-px)*(y2-py)) / area
                w2 = 1.0 - w0 - w1
                if w0 < 0 or w1 < 0 or w2 < 0:
                    continue
                z = w0*Z[t,0] + w1*Z[t,1] + w2*Z[t,2]
                if z < zbuf[y, x]:
                    zbuf[y, x] = z
                    img[y, x, 0] = C[t,0]; img[y, x, 1] = C[t,1]; img[y, x, 2] = C[t,2]

def render(el, az, name, W=1000, ss=3):
    S = W*ss
    e, a = np.radians(el), np.radians(az)
    Rz = np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
    Rx = np.array([[1,0,0],[0,np.cos(e),-np.sin(e)],[0,np.sin(e),np.cos(e)]])
    R = Rx @ Rz
    meshes = [(trimesh.load(f), np.array(c)) for f, c in PIECES]
    allv = np.vstack([m.vertices for m, _ in meshes]); ctr = allv.mean(0)*0 + (allv.max(0)+allv.min(0))/2
    Vall = (allv - ctr) @ R.T
    scale = 0.86*S / max(np.ptp(Vall[:,0]), np.ptp(Vall[:,2]))
    L = np.array([-0.45, -0.70, 0.55]); L /= np.linalg.norm(L)
    Hh = L + np.array([0., -1., 0.]); Hh /= np.linalg.norm(Hh)
    zbuf = np.full((S, S), np.inf); img = np.zeros((S, S, 3)); img[:] = (0.10, 0.11, 0.13)
    for m, col in meshes:
        V = (m.vertices - ctr) @ R.T
        N = m.face_normals @ R.T
        F = m.faces
        P = np.stack([S/2 + V[F][:,:,0]*scale, S/2 - V[F][:,:,2]*scale], axis=-1)
        Z = V[F][:,:,1]
        lam = np.clip(N @ L, 0, 1)
        spec = np.clip(N @ Hh, 0, 1)**60
        rim = np.clip(-N[:,1], 0, 1)
        C = col[None,:]*(0.16 + 0.80*lam[:,None] + 0.10*rim[:,None]) + 0.75*spec[:,None]
        raster(P.astype(np.float64), Z.astype(np.float64), np.clip(C, 0, 1), S, S, zbuf, img)
    out = Image.fromarray((img*255).astype(np.uint8)).resize((W, W), Image.LANCZOS)
    out.save(name)

render(90, 0, 'apercu_detaille_face.png')
render(38, 18, 'apercu_detaille_3-4.png')
render(6, 0, 'apercu_detaille_profil.png')
print('ok')
