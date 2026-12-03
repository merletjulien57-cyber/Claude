"""
Jeton "rose des vents" detaille - modele B-rep exact (CadQuery / OpenCascade).
Export : STEP (SolidWorks : Fichier > Ouvrir > .step), STL, DXF du profil de lettre.

Dos plat a z = 0, face decoree vers +Z. Cotes en mm.
"""
import math
import cadquery as cq

# ------------------------------------------------------------------ PARAMETRES
R_LONG, R_DIAG, R_CREUX = 20.0, 17.0, 8.5   # etoile : branches N/E/S/O, diagonales, creux
Z_ETOILE, H_ETOILE      = 1.2, 5.6          # epaisseur au bord des branches, montee des aretes

R_SPHERE, Z_SPHERE      = 9.6, -1.0         # boule centrale (rayon, altitude du centre)

R_SERTI_IN, R_SERTI_OUT, Z_SERTI = 7.6, 9.6, 4.6   # serti autour de la boule
R_FOND, Z_FOND                   = 13.6, 2.0       # fond de la gorge sombre
R_BAGUE_IN, R_BAGUE_OUT, Z_BAGUE = 11.2, 12.8, 3.0 # bague principale
R_COUR_IN, R_COUR_OUT, Z_COUR    = 13.4, 14.8, 2.6 # couronne exterieure segmentee
L_FENETRE_DIAG = 3.0     # fenetres de la couronne au droit des diagonales
L_FENTE        = 0.8     # fentes decoratives entre les branches

H_LETTRE, RELIEF_LETTRE, INCLINAISON = 10.0, 1.0, 12.0   # mm, mm, degres

# Profil de la lettre (dessin original : F gras, condense, terminaisons biseautees),
# en unites "hauteur = 11", avant inclinaison. Remplacable par n'importe quel contour.
PROFIL_F = [(0.0, 0.0), (3.6, 0.0), (3.6, 4.2), (5.7, 4.2), (6.2, 6.7),
            (3.6, 6.7), (3.6, 8.1), (7.0, 8.1), (7.6, 11.0), (0.0, 11.0)]
# -----------------------------------------------------------------------------


def etoile():
    """Etoile 8 branches a facettes : plaque + pyramide (arete vive sur chaque branche)."""
    pts = []
    for i in range(16):
        a = math.radians(i * 22.5)
        r = R_CREUX if i % 2 else (R_LONG if i % 4 == 0 else R_DIAG)
        pts.append((r * math.cos(a), r * math.sin(a)))
    plaque = cq.Workplane("XY").polyline(pts).close().extrude(Z_ETOILE)
    # pyramide : loft du contour de l'etoile vers un point au sommet
    base = cq.Wire.makePolygon([cq.Vector(x, y, Z_ETOILE) for x, y in pts], close=True)
    sommet = cq.Vector(0, 0, Z_ETOILE + H_ETOILE)
    faces = []
    for i in range(16):
        p1 = cq.Vector(*pts[i], Z_ETOILE)
        p2 = cq.Vector(*pts[(i + 1) % 16], Z_ETOILE)
        faces.append(cq.Face.makeFromWires(cq.Wire.makePolygon([p1, p2, sommet], close=True)))
    faces.append(cq.Face.makeFromWires(base))
    pyramide = cq.Solid.makeSolid(cq.Shell.makeShell(faces)).fix()
    return plaque.union(cq.Workplane().add(pyramide))


def anneau(r_in, r_out, h, chanfrein=0.0, conge=0.0):
    w = cq.Workplane("XY").circle(r_out).circle(r_in).extrude(h)
    if chanfrein:
        w = w.faces(">Z").edges().chamfer(chanfrein)
    if conge:
        w = w.faces(">Z").edges().fillet(conge)
    return w


def couronne():
    c = anneau(R_COUR_IN, R_COUR_OUT, Z_COUR, chanfrein=0.4)
    for k in range(4):                       # fenetres au droit des diagonales
        a = 45 + 90 * k
        c = c.cut(cq.Workplane("XY").rect(2 * R_COUR_OUT, L_FENETRE_DIAG)
                  .extrude(10).translate((R_COUR_OUT, 0, -1)).rotate((0, 0, 0), (0, 0, 1), a))
    for k in range(8):                       # fentes decoratives
        a = 22.5 + 45 * k
        c = c.cut(cq.Workplane("XY").rect(2 * R_COUR_OUT, L_FENTE)
                  .extrude(10).translate((R_COUR_OUT, 0, -1)).rotate((0, 0, 0), (0, 0, 1), a))
    return c


def boule():
    s = cq.Workplane("XY").sphere(R_SPHERE).translate((0, 0, Z_SPHERE))
    return s.intersect(cq.Workplane("XY").circle(R_SERTI_OUT).extrude(30))


def profil_lettre():
    k = H_LETTRE / 11.0
    sh = math.tan(math.radians(INCLINAISON))
    pts = [((x + sh * y) * k, y * k) for x, y in PROFIL_F]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    return [(x - cx, y - cy) for x, y in pts]


def lettre():
    prisme = cq.Workplane("XY").polyline(profil_lettre()).close().extrude(30).translate((0, 0, 2))
    peau = cq.Workplane("XY").sphere(R_SPHERE + RELIEF_LETTRE).translate((0, 0, Z_SPHERE))
    return prisme.intersect(peau)       # dessus de la lettre bombe, parallele a la boule


fond = cq.Workplane("XY").circle(R_FOND).extrude(Z_FOND)
serti = anneau(R_SERTI_IN, R_SERTI_OUT, Z_SERTI, conge=0.5)
bague = anneau(R_BAGUE_IN, R_BAGUE_OUT, Z_BAGUE, chanfrein=0.3)

jeton = (etoile().union(fond).union(couronne()).union(bague)
         .union(serti).union(boule()).union(lettre()))

solide = jeton.val()
print("valide            :", solide.isValid())
bb = solide.BoundingBox()
print("encombrement (mm) : %.1f x %.1f x %.1f" % (bb.xlen, bb.ylen, bb.zlen))
print("volume            : %.2f cm3  (laiton ~%.0f g, PLA ~%.0f g)"
      % (solide.Volume() / 1000, solide.Volume() / 1000 * 8.5, solide.Volume() / 1000 * 1.24))
print("faces             :", len(solide.Faces()))

cq.exporters.export(jeton, "jeton_detaille.step")

# Version multicorps coloree (corps or + lettre blanche) : SolidWorks relit les couleurs AP214
corps = (etoile().union(fond).union(couronne()).union(bague).union(serti).union(boule()))
lettre_seule = lettre().cut(boule())
assy = cq.Assembly(name="jeton")
assy.add(corps, name="corps", color=cq.Color(0.95, 0.68, 0.15))
assy.add(lettre_seule, name="lettre", color=cq.Color(0.97, 0.97, 0.96))
assy.save("jeton_couleurs.step")
cq.exporters.export(corps, "_rendu_corps.stl", tolerance=0.01, angularTolerance=0.08)
cq.exporters.export(lettre_seule, "_rendu_lettre.stl", tolerance=0.01, angularTolerance=0.08)
cq.exporters.export(jeton, "jeton_detaille.stl", tolerance=0.01, angularTolerance=0.1)
cq.exporters.export(cq.Workplane("XY").polyline(profil_lettre()).close(), "profil_lettre.dxf")
print("exports OK")
