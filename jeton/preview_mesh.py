"""Maillage de controle du jeton (memes cotes que la macro SolidWorks)."""
import numpy as np, trimesh
from shapely.geometry import Polygon

R_LONG, R_COURT, R_CREUX = 20.0, 17.5, 11.0
EP_ETOILE, R_DISQUE, EP_DISQUE = 3.0, 14.5, 5.0
R_DOME, H_DOME = 12.0, 4.0

pts = []
for i in range(16):
    a = i * 2*np.pi/16
    r = R_CREUX if i % 2 else (R_LONG if i % 4 == 0 else R_COURT)
    pts.append((r*np.cos(a), r*np.sin(a)))
star = trimesh.creation.extrude_polygon(Polygon(pts), EP_ETOILE)
star.apply_translation([0, 0, -EP_ETOILE/2])

disc = trimesh.creation.cylinder(radius=R_DISQUE, height=EP_DISQUE, sections=256)

a = EP_DISQUE/2
zc = a + H_DOME/2 - R_DOME**2/(2*H_DOME)
rc = (a + H_DOME) - zc
th = np.linspace(np.arcsin((a-zc)/rc), np.pi/2, 60)
prof = [(0.0, a)] + [(rc*np.cos(t), zc + rc*np.sin(t)) for t in th]
prof = np.array(prof)
prof = np.vstack([prof, prof[::-1]*[1, -1]])          # profil symetrique avers/revers
dome = trimesh.creation.revolve(prof, sections=256)

jeton = trimesh.boolean.union([star, disc, dome])
jeton.export('jeton_apercu.stl')
print('etanche (watertight) :', jeton.is_watertight)
print('volume   : %.2f cm3' % (jeton.volume/1000))
print('masse laiton (8.5)   : %.1f g' % (jeton.volume/1000*8.5))
print('encombrement (mm)    :', np.round(jeton.extents, 2))
