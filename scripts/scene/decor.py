"""Décor de l'extérieur (scène EXTERIEUR, collection DECOR) : anneaux de montagnes, sapins et rochers. Étape G.

Anneaux aux plans de la DA (réponse 2 : 60, 85, 120 m) : crête à pics et dents, ravines sur la face intérieure,
neige par couleur de sommets (attribut NEIGE) qui laisse la roche à nu dans les ravines.
Sapins : 2 modèles d'environ 400 triangles, étages de branches tombantes, neige sur le dessus (attribut NEIGE).
Les sapins vus de près à ARRIVÉE (decor.sapins.volume) prennent un sapin modélisé en volume (étape L2).
Rochers : 3 modèles Poly Haven (CC0) réduits à ~700 triangles, neige sur le dessus par la matière. Les rochers vus à
ARRIVÉE (decor.rochers.finsArrivee) prennent les mêmes scans réduits à 4 000 triangles (étape L2).
Sapins et rochers : doublons liés (mêmes données) pour devenir des instances à l'export.
"""

import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(__file__))
import commun  # noqa: E402

BASE = -35.0  # pied des anneaux, sous le bord du terrain
# (décalage radial, part de la hauteur) : face intérieure (vers la cabane) longue de 22 m, concave, puis l'arrière.
# Avec 11 m, la face montait de ~60 m presque à la verticale : des murs et des piliers dans le brouillard.
PROFIL = [(-22.0, 0.0), (-16.0, 0.4), (-11.0, 0.63), (-6.5, 0.8), (-2.8, 0.93), (0.0, 1.0), (5.0, 0.58), (14.0, 0.0)]
SOUS_TERRAIN = 1.0  # dans l'emprise du terrain, l'anneau reste au moins 1 m sous le sol (il ne le perce jamais)
PENTE_RACCORD = math.tan(math.radians(40))  # hors du terrain, l'anneau monte depuis son bord à 40° au plus (pas de mur)
ENFONCEMENT_ROCHER = 0.12  # les rochers entrent dans la neige (en part de leur échelle)
# Rochers : (dossier Poly Haven, maillage, matière, plus grande dimension au sol en mètres)
ROCHERS = [("rock_07", "ROCHER_A", "MAT_ROCHER_07", 2.0), ("boulder_01", "ROCHER_B", "MAT_BLOC_01", 2.3), ("rock_09", "ROCHER_C", "MAT_ROCHER_09", 2.4)]


def lisse(a: float, b: float, x: float) -> float:
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def sol(bvh: BVHTree, x: float, y: float) -> tuple[float, float] | None:
    """Hauteur du terrain et cosinus de sa pente au point (x, y)."""
    touche = bvh.ray_cast(Vector((x, y, 300.0)), Vector((0.0, 0.0, -1.0)))
    if touche[0] is None:
        return None
    return touche[0].z, abs(touche[1].z)


def matiere_montagnes(m: dict) -> bpy.types.Material:
    mat = bpy.data.materials.get("MAT_MONTAGNES") or bpy.data.materials.new("MAT_MONTAGNES")
    arbre = mat.node_tree
    p = next(nd for nd in arbre.nodes if nd.bl_idname == "ShaderNodeBsdfPrincipled")
    attr = next((nd for nd in arbre.nodes if nd.bl_idname == "ShaderNodeAttribute"), None) or arbre.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "NEIGE"
    melange = next((nd for nd in arbre.nodes if nd.bl_idname == "ShaderNodeMix"), None) or arbre.nodes.new("ShaderNodeMix")
    melange.data_type = "RGBA"
    melange.inputs[6].default_value = commun.lineaire(m["MAT_ROCHE"])
    melange.inputs[7].default_value = commun.lineaire(m["MAT_NEIGE"])
    arbre.links.new(attr.outputs["Color"], melange.inputs[0])
    arbre.links.new(melange.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.95
    return mat


def anneau(a: dict, rang: int, d: dict, bvh: BVHTree, rayon_terrain: float, col, mat) -> bpy.types.Object:
    """Une chaîne en silhouette tout autour : crête à pics et dents, ravines sur la face intérieure.

    NEIGE (couleur de sommets) : neige vers le haut, roche à nu dans les ravines et sur les arêtes raides.
    """
    n = a["triangles"] // (2 * (len(PROFIL) - 1))
    hmin, hmax = a["hauteur"]
    alea = random.Random(97 + rang)
    pics = [(alea.uniform(0, 2 * math.pi), math.radians(alea.uniform(7, 18))) for _ in range(a["pics"])]
    vallee, largeur = math.radians(d["ouvertureVallee"]["angle"]), math.radians(d["ouvertureVallee"]["largeur"]) / 2
    sommets, couleurs, faces = [], [], []
    for i in range(n):
        th = 2 * math.pi * i / n
        cercle = Vector((math.cos(th), math.sin(th), 0.0))
        bruit = (noise.noise(cercle * 3.0 + Vector((0, 0, rang * 10.0))) + 1) / 2
        dents = noise.ridged_multi_fractal(cercle * 9.0 + Vector((0, 0, rang * 7.0)), 0.9, 2.1, 4, 1.0, 2.0, noise_basis="PERLIN_ORIGINAL") / 2.5
        pic = max(math.exp(-(((th - c + math.pi) % (2 * math.pi) - math.pi) / w) ** 2) for c, w in pics)
        f = 0.28 * bruit + 0.57 * pic + 0.15 * min(1.0, dents)
        ecart_vallee = (th - vallee + math.pi) % (2 * math.pi) - math.pi
        f *= 1 - (1 - d["ouvertureVallee"]["facteur"]) * math.exp(-(ecart_vallee / largeur) ** 2)
        crete = hmin + (hmax - hmin) * f
        cote = rayon_terrain  # bord du terrain (disque de rayon rayonUtile)
        bord = sol(bvh, math.cos(th) * (cote - 1), math.sin(th) * (cote - 1))
        if bord is not None:  # toujours plus haut que le bord du terrain : pas de plateau qui dépasse
            crete = max(crete, bord[0] + 5 + 3 * rang)
        neige_crete = lisse(0.3, 0.7, (crete - hmin) / (hmax - hmin))
        # Ravines : bandes étroites le long de la pente, plus marquées à mi-hauteur
        ravine = (noise.noise(Vector((math.cos(th) * 26.0, math.sin(th) * 26.0, rang * 3.0))) + 1) / 2
        for dr, part in PROFIL:
            creux = 0.0 if part in (0.0, 1.0) or dr > 0 else (ravine - 0.5) * 0.16 * math.sin(math.pi * part)
            r = a["rayon"] + dr + creux * 6.0
            z = BASE + (crete - BASE) * (part - creux * 0.4)
            if r < cote:
                dessous = sol(bvh, math.cos(th) * r, math.sin(th) * r)
                if dessous is not None:
                    z = min(z, dessous[0] - SOUS_TERRAIN)
            elif bord is not None:
                z = min(z, bord[0] + (r - cote) * PENTE_RACCORD)
            sommets.append((math.cos(th) * r, math.sin(th) * r, z))
            # Couloirs de roche : seulement dans la moitié haute, effilés vers le bas (sinon, dans le brouillard, la
            # face enneigée disparaît et il ne reste que des bandes sombres verticales, comme des piliers)
            couloir = lisse(0.5, 0.75, part) * (1 - lisse(0.94, 1.0, part))
            roche_nue = 0.6 * lisse(0.6, 0.78, ravine) * couloir * (1.0 if dr < 0 else 0.4)
            couleurs.append(max(0.0, neige_crete * (part ** 1.6) * (1 - 0.8 * roche_nue) + 0.25 * (part > 0.5) * (1 - roche_nue)))
    k = len(PROFIL)
    for i in range(n):
        j = (i + 1) % n
        for s_ in range(k - 1):
            faces.append((i * k + s_, j * k + s_, j * k + s_ + 1, i * k + s_ + 1))
    obj = commun.objet(a["nom"], sommets, faces, col, mat)
    attr = obj.data.color_attributes.new("NEIGE", "FLOAT_COLOR", "POINT")
    for idx, v in enumerate(couleurs):
        v = min(1.0, v)
        attr.data[idx].color = (v, v, v, 1.0)
    return obj


def sapin(nom: str, hauteur: float, rayon: float, etages: int, graine: int, mat) -> bpy.types.Mesh:
    """Sapin : tronc court, étages de branches tombantes (pointes et creux), dessus enneigé (NEIGE), dessous sombre.

    Étape H : 10 à 13 branches par étage, longueur, angle et chute tirés au hasard, étages décalés et un peu plus
    épais (ils se recouvrent) : les sapins de l'étape G étaient trop réguliers. Moins de 600 triangles.
    """
    alea = random.Random(graine)
    sommets, neige, faces = [], [], []

    def ajouter(p, v) -> int:
        sommets.append(p)
        neige.append(v)
        return len(sommets) - 1

    # Tronc : prisme à 6 pans, visible seulement sous le premier étage
    rt = 0.06 * hauteur / 5
    bas = [ajouter((rt * math.cos(a * math.pi / 3), rt * math.sin(a * math.pi / 3), -0.3), 0.0) for a in range(6)]
    haut = [ajouter((rt * math.cos(a * math.pi / 3), rt * math.sin(a * math.pi / 3), 0.9), 0.0) for a in range(6)]
    faces += [(bas[a], bas[(a + 1) % 6], haut[(a + 1) % 6], haut[a]) for a in range(6)]
    z0 = 0.45
    for e in range(etages):
        f = e / etages
        z_bas = z0 + (hauteur - z0) * 0.9 * f ** 0.95
        epaisseur = (hauteur - z0) * (0.36 - 0.14 * f)
        z_haut = hauteur if e == etages - 1 else z_bas + epaisseur
        r = rayon * (1 - f) ** 0.9 * alea.uniform(0.9, 1.08) + 0.12
        decalage = alea.uniform(0, 2 * math.pi)
        branches = alea.randint(10, 13)
        cx, cy = (alea.uniform(-0.04, 0.04) * r for _ in range(2))  # étage un peu décentré : le tronc n'est pas un axe parfait
        tombe = 0.18 * r
        sommet = ajouter((cx * 0.3, cy * 0.3, z_haut), 0.95)
        milieu, dessus, dessous = [], [], []
        for k in range(branches):
            a = decalage + 2 * math.pi * (k + alea.uniform(-0.22, 0.22)) / branches
            m = a + math.pi / branches * alea.uniform(0.6, 1.4)
            milieu.append(ajouter((cx + 0.45 * r * math.cos(m), cy + 0.45 * r * math.sin(m), z_bas + alea.uniform(0.45, 0.65) * epaisseur), alea.uniform(0.6, 0.9)))
            longue = (r * alea.uniform(0.75, 1.15), -tombe * alea.uniform(0.6, 1.5))
            creux = (0.72 * r * alea.uniform(0.85, 1.1), alea.uniform(0.05, 0.18) * epaisseur)
            for pointe, (rr, dz) in enumerate((longue, creux)):
                b = a + pointe * math.pi / branches * alea.uniform(0.8, 1.2)
                p = (cx + rr * math.cos(b), cy + rr * math.sin(b), z_bas + dz)
                dessus.append(ajouter(p, 0.42 if pointe == 0 else 0.6))
                dessous.append(ajouter(p, 0.0))
        centre_dessous = ajouter((cx, cy, z_bas + 0.3 * epaisseur), 0.0)
        m2 = 2 * branches
        for k in range(branches):
            kn = (k + 1) % branches
            faces.append((sommet, milieu[k], milieu[kn]))
            faces.append((milieu[k], dessus[2 * k], dessus[2 * k + 1]))
            faces.append((milieu[k], dessus[2 * k + 1], milieu[kn]))
            faces.append((milieu[kn], dessus[2 * k + 1], dessus[(2 * k + 2) % m2]))
        faces += [(centre_dessous, dessous[(i + 1) % m2], dessous[i]) for i in range(m2)]
    me = bpy.data.meshes.get(nom)
    if me is not None:
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(nom)
    me.from_pydata(sommets, [], faces)
    me.validate()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    attr = me.color_attributes.new("NEIGE", "FLOAT_COLOR", "POINT")
    for i, v in enumerate(neige):
        attr.data[i].color = (v, v, v, 1.0)
    me.materials.append(mat)
    return me


def sapin_volume(nom: str, hauteur: float, rayon: float, graine: int, mat) -> bpy.types.Mesh:
    """Sapin en volume (étape L2, adopté le 16/12/2026), pour les sapins vus de près à ARRIVÉE : tronc effilé, étages
    de branches tous les 30 cm. Chaque branche est un toit fin (arête relevée, bords plus bas, dentelés entre les
    segments) posé sur un dessous sombre : du volume, des trouées entre les étages, et de la neige seulement sur le
    dessus (NEIGE, comme les autres sapins)."""
    alea = random.Random(graine)
    sommets, neige, faces = [], [], []

    def point(p, v) -> int:
        sommets.append(tuple(p))
        neige.append(v)
        return len(sommets) - 1

    def face(ids, vers_le_haut: bool) -> None:
        a, b, c = (Vector(sommets[i]) for i in ids)
        n = (b - a).cross(c - a)
        faces.append(ids if (n.z >= 0) == vers_le_haut else ids[::-1])

    # Tronc : prisme à 8 pans effilé, visible sous les premières branches
    pans, rb, rh = 8, 0.075 * hauteur / 5, 0.015
    bas = [point((rb * math.cos(2 * math.pi * k / pans), rb * math.sin(2 * math.pi * k / pans), -0.3), 0.0) for k in range(pans)]
    haut = [point((rh * math.cos(2 * math.pi * k / pans), rh * math.sin(2 * math.pi * k / pans), 0.93 * hauteur), 0.0) for k in range(pans)]
    faces.extend((bas[k], bas[(k + 1) % pans], haut[(k + 1) % pans], haut[k]) for k in range(pans))

    def branche(angle: float, z: float, longueur: float, neige_max: float) -> None:
        segments = 4
        u = Vector((math.cos(angle), math.sin(angle), 0.0))
        v = Vector((-math.sin(angle), math.cos(angle), 0.0))
        chute, courbe = alea.uniform(0.8, 1.3), alea.uniform(-0.12, 0.12)
        epine, dessous = [], []
        bords = {1: ([], [], [], []), -1: ([], [], [], [])}  # (bord dessus, pointe dessus, bord dessous, pointe dessous)
        for i in range(segments + 1):
            t = i / segments
            axe = (u + v * courbe * t * t).normalized()
            p = axe * (0.04 + longueur * t) + Vector((0, 0, z + longueur * (0.10 * t - 0.32 * t * t * chute)))
            w = 0.36 * longueur * math.sin(math.pi * min(1.0, t ** 0.8 * 0.92 + 0.04)) * (1 - 0.3 * t)
            epine.append(point(p + Vector((0, 0, 0.12 * w)), neige_max * (1 - 0.3 * t)))
            dessous.append(point(p - Vector((0, 0, 0.10 * w)), 0.0))
            for s in (1, -1):
                e = p + v * (s * w) - Vector((0, 0, 0.35 * w))
                bords[s][0].append(point(e, 0.7 * neige_max))
                bords[s][2].append(point(e, 0.0))
                if i < segments:  # pointe dentelée entre deux points de l'arête
                    tm = (i + 0.5) / segments
                    pm = axe * (0.04 + longueur * tm) + Vector((0, 0, z + longueur * (0.10 * tm - 0.32 * tm * tm * chute)))
                    wm = 0.36 * longueur * math.sin(math.pi * min(1.0, tm ** 0.8 * 0.92 + 0.04)) * (1 - 0.3 * tm)
                    q = pm + v * (s * wm * 1.35) + u * (0.06 * longueur) - Vector((0, 0, 0.5 * wm))
                    bords[s][1].append(point(q, 0.45 * neige_max))
                    bords[s][3].append(point(q, 0.0))
        for s in (1, -1):
            ed, pd, eb, pb = bords[s]
            for i in range(segments):
                face((epine[i], ed[i], pd[i]), True)
                face((epine[i], pd[i], epine[i + 1]), True)
                face((epine[i + 1], pd[i], ed[i + 1]), True)
                face((dessous[i], eb[i], pb[i]), False)
                face((dessous[i], pb[i], dessous[i + 1]), False)
                face((dessous[i + 1], pb[i], eb[i + 1]), False)

    z0, pas = 0.5, 0.30
    z = z0
    while z < hauteur - 0.45:
        f = (z - z0) / (hauteur - z0)
        longueur = rayon * (1 - f) ** 0.95 * alea.uniform(0.85, 1.1) + 0.12
        nombre = max(4, round(8 - 3 * f)) + alea.randint(0, 1)
        phase = alea.uniform(0, 2 * math.pi)
        neige_max = alea.uniform(0.75, 0.95) * (0.85 + 0.15 * f)
        for k in range(nombre):
            branche(phase + 2 * math.pi * (k + alea.uniform(-0.25, 0.25)) / nombre, z, longueur, neige_max)
        if f < 0.85:  # branches courtes entre deux étages : moins de vide régulier
            for k in range(2):
                branche(phase + math.pi * (k + alea.uniform(0.3, 0.7)), z + pas / 2, 0.6 * longueur, 0.8 * neige_max)
        z += pas * alea.uniform(0.9, 1.1)
    # Flèche : petit cône enneigé
    pointe = point((0, 0, hauteur), 0.9)
    anneau = [point((0.09 * math.cos(2 * math.pi * k / 6), 0.09 * math.sin(2 * math.pi * k / 6), hauteur - 0.5), 0.5) for k in range(6)]
    for k in range(6):
        face((anneau[k], anneau[(k + 1) % 6], pointe), True)

    ancien = bpy.data.meshes.get(nom)
    if ancien is not None:
        bpy.data.meshes.remove(ancien)
    me = bpy.data.meshes.new(nom)
    me.from_pydata(sommets, [], faces)
    me.validate()
    me.shade_smooth()
    attr = me.color_attributes.new("NEIGE", "FLOAT_COLOR", "POINT")
    for i, v in enumerate(neige):
        attr.data[i].color = (v, v, v, 1.0)
    me.materials.append(mat)
    return me


def rocher_modele(dossier: str, nom: str, mat, taille: float, triangles: int) -> bpy.types.Mesh:
    """Rocher Poly Haven réduit, mis à l'échelle (plus grande dimension au sol = taille), origine au centre bas."""
    objets = commun.importer_gltf(commun.chemin("blender", "source", "polyhaven", dossier, f"{dossier}_1k.gltf"))
    commun.nettoyer_import(objets)
    bpy.context.view_layer.update()
    obj = next(o for o in objets if o.type == "MESH")
    obj.data.transform(obj.matrix_world)
    obj.parent = None
    obj.matrix_basis.identity()
    commun.reduire(obj, triangles)
    xs, ys, zs = ([v.co[i] for v in obj.data.vertices] for i in range(3))
    echelle = taille / max(max(xs) - min(xs), max(ys) - min(ys))
    centre = Vector(((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, min(zs) + 0.2 * (max(zs) - min(zs))))
    obj.data.transform(Matrix.Scale(echelle, 4) @ Matrix.Translation(-centre))
    me = obj.data
    for o in objets:
        bpy.data.objects.remove(o, do_unlink=True)
    ancien = bpy.data.meshes.get(nom)
    if ancien is not None and ancien != me:
        bpy.data.meshes.remove(ancien)
    me.name = nom
    me.materials.clear()
    me.materials.append(mat)
    return me


def placer(nom_base: str, maillages: list, nombre: int, accepter, alea: random.Random, col, enfoncement: float, echelles: tuple[float, float]) -> int:
    """Pose `nombre` doublons liés là où `accepter(x, y)` renvoie une hauteur ; renvoie le nombre posé."""
    poses = 0
    for _ in range(4000):
        if poses == nombre:
            break
        r, th = alea.uniform(9, 52), alea.uniform(0, 2 * math.pi)
        x, y = r * math.cos(th), r * math.sin(th)
        z = accepter(x, y)
        if z is None:
            continue
        me = maillages[poses % len(maillages)]
        obj = bpy.data.objects.new(f"{nom_base}_{poses + 1:02d}", me)
        e = alea.uniform(*echelles)
        obj.scale = (e, e, e)
        obj.location = (x, y, z - enfoncement * e)
        obj.rotation_euler = (0.0, 0.0, alea.uniform(0, 2 * math.pi))
        col.objects.link(obj)
        poses += 1
    return poses


def pente_deg(bvh: BVHTree, x: float, y: float) -> float | None:
    pose = sol(bvh, x, y)
    return None if pose is None else math.degrees(math.acos(min(1.0, pose[1])))


def montee(bvh: BVHTree, x: float, y: float) -> Vector | None:
    """Direction de la montée (gradient du terrain), par différences finies sur 1 m."""
    hs = [sol(bvh, x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    if any(h is None for h in hs):
        return None
    g = Vector((hs[0][0] - hs[1][0], hs[2][0] - hs[3][0]))
    return g.normalized() if g.length > 1e-6 else None


def placer_amas(ro: dict, maillages: list, bvh: BVHTree, loin_du_chemin, col, sommet: tuple[float, float]) -> int:
    """Rochers en amas au pied des pentes (pente douce juste sous une pente forte), puis quelques isolés.

    Un rocher qui roule s'arrête là où la pente faiblit : au pied de la falaise, au bas des flancs du sommet.
    Dans chaque amas, un gros bloc et des plus petits, étirés le long de la courbe de niveau, un peu vers l'aval.
    """
    alea = random.Random(ro["graine"])
    candidats = []
    pas = ro["grille"]
    n = int(54 / pas)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = i * pas, j * pas
            r = math.hypot(x, y)
            if not 12 <= r <= 54 or math.hypot(x, y - 2) < ro["distanceCabaneMin"] or not loin_du_chemin(x, y, 3.0):
                continue
            ici, u = pente_deg(bvh, x, y), montee(bvh, x, y)
            if ici is None or u is None or ici > 26:
                continue
            dessus = [pente_deg(bvh, x + u.x * k, y + u.y * k) for k in (3.0, 6.0)]
            if any(p is None for p in dessus) or max(dessus) < 30:
                continue
            candidats.append((max(dessus) - ici, x, y, u))
    candidats.sort(key=lambda c: -c[0])

    def secteur(x: float, y: float) -> int:
        return int(((math.atan2(y, x) + math.pi) / (math.pi / 2))) % 4

    def libre(x: float, y: float, centres: list) -> bool:
        """Assez loin des autres amas, et pas plus de maxParSecteur amas dans le même quart autour de la cabane."""
        if any(math.hypot(x - cx, y - cy) < ro["espacementAmas"] for _, cx, cy, _ in centres):
            return False
        if sum((cx > 0) == (x > 0) for _, cx, cy, _ in centres) >= ro["maxParCote"]:  # la falaise ne prend pas tout
            return False
        return sum(secteur(cx, cy) == secteur(x, y) for _, cx, cy, _ in centres) < ro["maxParSecteur"]

    # D'abord un amas au pied du sommet (le meilleur candidat de l'anneau autour de lui), puis les autres.
    dmin, dmax = ro["piedSommet"]
    pied = [c for c in candidats if dmin <= math.hypot(c[1] - sommet[0], c[2] - sommet[1]) <= dmax]
    centres = pied[:1]
    for cand in candidats:
        if len(centres) == len(ro["amas"]):
            break
        if libre(cand[1], cand[2], centres):
            centres.append(cand)

    poses = []

    def poser(x: float, y: float, echelle: float) -> bool:
        pose = sol(bvh, x, y)
        if pose is None or math.hypot(x, y - 2) < ro["distanceCabaneMin"] or not loin_du_chemin(x, y, 3.0):
            return False
        me = maillages[len(poses) % len(maillages)]
        obj = bpy.data.objects.new(f"ROCHER_{len(poses) + 1:02d}", me)
        obj.scale = (echelle, echelle, echelle * alea.uniform(0.75, 1.0))
        obj.location = (x, y, pose[0] - ENFONCEMENT_ROCHER * echelle)
        obj.rotation_euler = (alea.uniform(-0.25, 0.25), alea.uniform(-0.25, 0.25), alea.uniform(0, 2 * math.pi))
        col.objects.link(obj)
        poses.append(obj)
        return True

    for (_, cx, cy, u), taille in zip(centres, ro["amas"]):
        courbe = Vector((-u.y, u.x))  # le long de la courbe de niveau
        poser(cx, cy, alea.uniform(1.5, 1.9))
        essais = 0
        posees = 1
        while posees < taille and essais < 60:
            essais += 1
            dc, dm = alea.gauss(0.0, 2.2), alea.gauss(-0.6, 0.9)  # étiré le long de la pente, un peu vers l'aval
            x, y = cx + courbe.x * dc + u.x * dm, cy + courbe.y * dc + u.y * dm
            distance = math.hypot(x - cx, y - cy)
            if poser(x, y, max(0.45, alea.uniform(0.8, 1.25) - 0.12 * distance)):
                posees += 1
    isoles = 0
    for _ in range(2000):
        if isoles == ro["isoles"]:
            break
        r, th = alea.uniform(14, 50), alea.uniform(0, 2 * math.pi)
        x, y = r * math.cos(th), r * math.sin(th)
        p = pente_deg(bvh, x, y)
        if p is None or p < 18 or any(math.hypot(x - o.location.x, y - o.location.y) < 8 for o in poses):
            continue
        if poser(x, y, alea.uniform(0.7, 1.3)):
            isoles += 1
    col["amas_rochers"] = [[round(cx, 1), round(cy, 1)] for _, cx, cy, _ in centres]
    return len(poses)


def main() -> dict:
    c = commun.cotes()
    d, m = c["decor"], c["materiaux"]
    sc = bpy.data.scenes["EXTERIEUR"]
    col = commun.collection(sc, "DECOR")
    commun.vider(col)
    terrain = bpy.data.objects["TERRAIN"]
    bvh = BVHTree.FromPolygons([terrain.matrix_basis @ v.co for v in terrain.data.vertices], [p.vertices[:] for p in terrain.data.polygons])
    chemin = [v.co.copy() for v in bpy.data.objects["PATH_AVATAR"].data.vertices]

    mat_montagnes = matiere_montagnes(m)
    anneaux = [anneau(a, i, d, bvh, c["terrain"]["rayonUtile"], col, mat_montagnes) for i, a in enumerate(d["anneaux"])]

    couloir = d["couloirCameras"]
    vues = [(Vector(cam["position"][:2]), Vector(cam["cible"][:2])) for nom, cam in c["cameras"].items()
            if nom.removeprefix("ANCHOR_CAM_").removesuffix("_MOBILE") in ("GENESE", "LARGE", "ARRIVEE")]

    def loin_du_chemin(x: float, y: float, marge: float) -> bool:
        if min((p.x - x) ** 2 + (p.y - y) ** 2 for p in chemin) <= marge ** 2:
            return False
        q = Vector((x, y))
        for a, b in vues:  # rien dans le champ proche d'une caméra extérieure
            fin = a + (b - a) * couloir["part"]
            u = max(0.0, min(1.0, (q - a).dot(fin - a) / max((fin - a).length_squared, 1e-9)))
            if (q - (a + (fin - a) * u)).length < couloir["rayon"]:
                return False
        return True

    s = d["sapins"]
    mat_sapin = commun.materiau("MAT_SAPIN", m["MAT_SAPIN"], 0.9)
    modeles = [("SAPIN_A", 7.0, 1.9, 7, 1), ("SAPIN_B", 4.5, 1.35, 6, 2)]  # nom, hauteur, rayon, étages, graine
    sapins = [sapin(nom, h, r, e, g, mat_sapin) for nom, h, r, e, g in modeles]

    def ok_sapin(x: float, y: float):
        pose = sol(bvh, x, y)
        if pose is None or math.hypot(x, y - 2) < s["distanceCabaneMin"] or not loin_du_chemin(x, y, s["distanceCheminMin"]):
            return None
        if abs(x) < 9 and -32 < y < -2:  # couloir de vue devant la façade (caméras GENESE et ACCUEIL vers dehors)
            return None
        return pose[0] if pose[1] > math.cos(math.radians(s["penteMax"])) else None

    n_sapins = placer("SAPIN", sapins, s["nombre"], ok_sapin, random.Random(s["graine"]), col, 0.3, (0.8, 1.25))
    # Étape L2 : après le placement (le tirage au hasard ne change pas), les sapins vus de près prennent le sapin en
    # volume, à la hauteur de leur modèle d'origine
    v = s["volume"]
    volume = sapin_volume("SAPIN_VOLUME", v["hauteur"], v["rayon"], v["graine"], mat_sapin)
    hauteurs = {nom: h for nom, h, *_ in modeles}
    for nom in v["objets"]:
        o = bpy.data.objects[nom]
        o.scale = o.scale * (hauteurs[o.data.name] / v["hauteur"])
        o.data = volume

    ro = d["rochers"]
    rochers = [rocher_modele(dossier, nom, commun.materiau(mat, m["MAT_ROCHE"], 0.9), taille, ro["trianglesParModele"]) for dossier, nom, mat, taille in ROCHERS]

    so = c["terrain"]["sommet"]
    n_rochers = placer_amas(ro, rochers, bvh, loin_du_chemin, col, (so["x"], so["y"]))
    # Étape L2 : les rochers vus à ARRIVÉE passent sur les mêmes scans, moins réduits (après le placement)
    fins = {nom: rocher_modele(dossier, f"{nom}_FIN", bpy.data.materials[mat], taille, ro["trianglesFins"]) for dossier, nom, mat, taille in ROCHERS}
    for nom in ro["finsArrivee"]:
        o = bpy.data.objects[nom]
        o.data = fins[o.data.name]
    return {
        "anneaux": {a.name: commun.triangles([a]) for a in anneaux},
        "sapins": n_sapins, "rochers": n_rochers, "sapins_volume": v["objets"], "rochers_fins": ro["finsArrivee"],
        "triangles_sapin_volume": sum(len(p.vertices) - 2 for p in volume.polygons), "amas": [[float(v) for v in a] for a in col.get("amas_rochers", [])],
        "triangles_decor": commun.triangles(col.objects),
    }


if __name__ == "__main__":
    __result__ = main()
