"""Phase 02 · greffe de la tête retenue sur un corps (exécuté DANS Blender).

Depuis le serveur MCP de Blender :
    exec(open(r"C:/dev/portfolio/scripts/avatar/blender/greffe.py", encoding="utf-8").read())

Ordre : sources() → mesures (cols, épaules, repères du visage) → greffer() → etape-d.py (décimation,
UV, cuissons). La tête générée seule (buste) remplace la tête du corps ; la coupe passe dans le cou,
au-dessus des cols, et les deux cous se recouvrent avant l'union.
"""

exec(open(r"C:/dev/portfolio/scripts/avatar/blender/etape-d.py", encoding="utf-8").read())

from mathutils.bvhtree import BVHTree


# ---------- sources ----------

def source_tete(essai: str, nom: str = "tete"):
    """Importe le buste dans SRC, à la taille et à la place de la tête de l'avatar (sommet à 1,75 m)."""
    obj = importer(essai)
    _, pose = normaliser_tete(obj, False)
    activer(obj)
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.name = f"SRC_{nom}"
    ranger(obj, "SRC")
    obj["pose"] = json.dumps(pose)
    return obj


def image_couleur(obj):
    """Texture de couleur du matériau généré (entrée Base Color du Principled BSDF)."""
    mat = obj.material_slots[0].material
    bsdf = next(n for n in mat.node_tree.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")
    return bsdf.inputs["Base Color"].links[0].from_node.image


def couleurs_sommets(obj, cote: int = 1024) -> np.ndarray:
    """Couleur de la texture en chaque sommet (0 à 255), lue sur une copie réduite de l'image."""
    petit = image_couleur(obj).copy()
    petit.scale(cote, cote)
    px = np.empty(cote * cote * 4, dtype=np.float32)
    petit.pixels.foreach_get(px)
    px = px.reshape(cote, cote, 4)
    bpy.data.images.remove(petit)
    me = obj.data
    vi = np.empty(len(me.loops), dtype=np.int32)
    me.loops.foreach_get("vertex_index", vi)
    uv = np.empty(len(me.loops) * 2, dtype=np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    avec_face, premier = np.unique(vi, return_index=True)
    u = uv[premier] % 1.0
    i = np.clip((u[:, 1] * cote).astype(int), 0, cote - 1)
    j = np.clip((u[:, 0] * cote).astype(int), 0, cote - 1)
    # Un sommet isolé (sans face, après une coupe) n'a pas d'UV : il reste noir, ni peau ni tissu.
    couleurs = np.zeros((len(me.vertices), 3), dtype=np.float32)
    couleurs[avec_face] = px[i, j, :3] * 255
    return couleurs


def est_peau_rvb(c: np.ndarray) -> np.ndarray:
    r, g, b = c[:, 0], c[:, 1], c[:, 2]
    return (r > g) & (g > b) & (r - b > 22) & (0.2126 * r + 0.7152 * g + 0.0722 * b > 70)


def est_chemise_rvb(c: np.ndarray) -> np.ndarray:
    lum = 0.2126 * c[:, 0] + 0.7152 * c[:, 1] + 0.0722 * c[:, 2]
    return (lum > 150) & (c.max(axis=1) - c.min(axis=1) < 32)


# ---------- mesures du cou ----------

SECTEURS_COU = ("devant", "devant-côté", "côté", "arrière-côté", "arrière")


def secteur_cou(x: np.ndarray, y: np.ndarray, y_axe: float) -> np.ndarray:
    """Secteur de 0 (devant, vers -Y) à 4 (arrière), symétrique gauche-droite."""
    angle = np.degrees(np.arctan2(np.abs(x), -(y - y_axe)))  # 0° devant, 180° derrière
    return np.clip((angle / 36).astype(int), 0, 4)


def ligne_du_col(co: np.ndarray, couleurs: np.ndarray, z_bas: float, z_haut: float, rayon: float = 0.13) -> dict:
    """Haut du col de chemise autour du cou, par secteur, et bas de la peau du cou.

    On regarde un cylindre autour de l'axe du cou : le col est le tissu clair le plus haut du
    secteur ; au-dessus, il ne reste que la peau du cou.
    """
    zone = (co[:, 2] > z_bas) & (co[:, 2] < z_haut) & (np.abs(co[:, 0]) < rayon)
    cou = zone & est_peau_rvb(couleurs)
    y_axe = float((co[cou, 1].min() + co[cou, 1].max()) / 2)
    pres = zone & (np.hypot(co[:, 0], co[:, 1] - y_axe) < rayon)
    sect = secteur_cou(co[:, 0], co[:, 1], y_axe)
    chemise = pres & est_chemise_rvb(couleurs)
    res = {"y_axe": round(y_axe, 4), "col_haut_m": {}, "peau_rayon_cm": {}}
    for k, nom in enumerate(SECTEURS_COU):
        m = chemise & (sect == k)
        res["col_haut_m"][nom] = round(float(np.percentile(co[m, 2], 99.5)), 4) if m.sum() > 50 else None
        p = pres & est_peau_rvb(couleurs) & (sect == k)
        res["peau_rayon_cm"][nom] = round(100 * float(np.median(np.hypot(co[p, 0], co[p, 1] - y_axe))), 1) if p.sum() > 50 else None
    return res


def bord_epaules(co: np.ndarray, distances: tuple) -> dict:
    """Hauteur du bord supérieur des épaules vu de face, à plusieurs distances de l'axe (moyenne des deux côtés)."""
    res = {}
    for d in distances:
        hauteurs = []
        for signe in (-1, 1):
            bande = co[np.abs(co[:, 0] - signe * d) < 0.003]
            hauteurs.append(float(bande[:, 2].max()))
        res[round(d, 3)] = [round(h, 4) for h in hauteurs]
    return res


def profil_fin(co: np.ndarray, z_bas: float, z_haut: float, pas: float = 0.0008) -> np.ndarray:
    """Profil avant sur l'axe (|x| < 6 mm) : (z, y le plus en avant), tous les 0,8 mm."""
    axe = co[(np.abs(co[:, 0]) < 0.006) & (co[:, 2] > z_bas - 0.002) & (co[:, 2] < z_haut + 0.002)]
    ordre = np.argsort(axe[:, 2])
    axe = axe[ordre]
    points = []
    for z in np.arange(z_bas, z_haut, pas):
        i0, i1 = np.searchsorted(axe[:, 2], [z - pas, z + pas])
        if i1 > i0:
            points.append((float(z), float(axe[i0:i1, 1].min())))
    return np.array(points)


def reperes_profil(co: np.ndarray, z_bas: float, z_haut: float) -> dict:
    """Repères du profil du visage, du nez au menton, lus comme des creux et des bosses du profil.

    bout du nez (bosse), base du nez (creux), lèvre du haut (bosse), bouche (creux entre les lèvres),
    lèvre du bas (bosse), sillon sous la lèvre (creux), menton (bosse), dessous du menton.
    """
    p = profil_fin(co, z_bas, z_haut)[::-1]  # du haut vers le bas
    z = p[:, 0]
    y = np.convolve(np.pad(p[:, 1], 3, mode="edge"), np.ones(7) / 7, mode="valid")  # lissage sur 5 mm
    i = int(np.argmin(y))  # bout du nez : point le plus en avant
    noms = ("base_nez", "levre_haut", "bouche", "levre_bas", "sillon", "menton")
    res = {"bout_nez": [round(float(z[i]), 4), round(float(y[i]), 4)]}
    seuil = 0.0006  # un creux ou une bosse compte à partir de 0,6 mm
    k = 0
    cherche_creux = True  # un creux est un point en retrait : y plus grand
    i_extreme = i
    for j in range(i + 1, len(z)):
        if cherche_creux:
            if y[j] > y[i_extreme]:
                i_extreme = j
            elif y[j] < y[i_extreme] - seuil:
                res[noms[k]] = [round(float(z[i_extreme]), 4), round(float(y[i_extreme]), 4)]
                k, cherche_creux, i_extreme = k + 1, False, j
        else:
            if y[j] < y[i_extreme]:
                i_extreme = j
            elif y[j] > y[i_extreme] + seuil:
                res[noms[k]] = [round(float(z[i_extreme]), 4), round(float(y[i_extreme]), 4)]
                k, cherche_creux, i_extreme = k + 1, True, j
        if k == len(noms):
            # Dessous du menton : le profil a reculé de 12 mm derrière le menton
            for m in range(j, len(z)):
                if y[m] > res["menton"][1] + 0.012:
                    res["dessous_menton"] = [round(float(z[m]), 4), round(float(y[m]), 4)]
                    break
            break
    return res


# ---------- greffe ----------

DESCENTE_TETE = 0.0266   # m : la tête descend pour laisser 2,5 cm de cou entre le menton et les pointes du col
AVANCE_TETE = -0.005     # m : l'axe du cou du buste est 5 mm derrière celui des corps
RECOUVREMENT = 0.015     # m : hauteur sur laquelle les deux cous se recouvrent avant l'union
MARGE_COL = 0.004        # m : la coupe du corps passe 4 mm au-dessus du col
RAYON_SECTEUR = 0.07     # m : rayon du cou, pour passer des secteurs aux positions avant-arrière


def toit_du_corps(col: dict) -> list:
    """Profil (y, z) de la coupe du corps : une ligne brisée qui reste au-dessus du col partout.

    Le col monte vite du devant vers les côtés, puis lentement vers la nuque : la coupe suit cette
    forme. Devant, le corps garde la peau du bas du cou visible dans l'ouverture de la chemise.
    """
    h, ya = col["col_haut_m"], col["y_axe"]
    c36, c72 = RAYON_SECTEUR * math.cos(math.radians(36)), RAYON_SECTEUR * math.cos(math.radians(72))
    nuque = max(h["arrière"], h["arrière-côté"]) + MARGE_COL
    devant = h["devant-côté"] + MARGE_COL - 0.025
    return [(-0.6, devant), (ya - 0.10, devant), (ya - c36, h["devant-côté"] + MARGE_COL),
            (ya - c72, h["côté"] + MARGE_COL), (ya + c72, h["arrière-côté"] + MARGE_COL),
            (ya + c36, nuque), (0.6, nuque)]


def hauteur_toit(toit: list, y: np.ndarray) -> np.ndarray:
    ys, zs = zip(*toit)
    return np.interp(y, ys, zs)


def prisme(nom: str, toit: list, decalage: float = 0.0):
    """Volume situé sous le toit (décalé en hauteur), large de 2 m : sert d'emporte-pièce."""
    me = bpy.data.meshes.new(nom)
    bm = bmesh.new()
    contour = [(y, z + decalage) for y, z in toit] + [(toit[-1][0], -0.5), (toit[0][0], -0.5)]
    gauche = [bm.verts.new((-1.0, y, z)) for y, z in contour]
    droite = [bm.verts.new((1.0, y, z)) for y, z in contour]
    n = len(contour)
    bm.faces.new(gauche)
    bm.faces.new(droite[::-1])
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((gauche[j], gauche[i], droite[i], droite[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def copie(src, nom: str):
    obj = src.copy()
    obj.data = src.data.copy()
    obj.name = nom
    bpy.context.scene.collection.objects.link(obj)
    obj.hide_render = False
    return obj


def supprimer_sommets(obj, masque: np.ndarray) -> int:
    """Supprime les sommets marqués (maillage dense : par l'opérateur, pas sommet par sommet)."""
    activer(obj)
    me = obj.data
    me.polygons.foreach_set("select", np.zeros(len(me.polygons), dtype=bool))
    me.edges.foreach_set("select", np.zeros(len(me.edges), dtype=bool))
    me.vertices.foreach_set("select", masque.astype(bool))
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_mode(type="VERT")
    bpy.ops.mesh.delete(type="VERT")
    bpy.ops.object.mode_set(mode="OBJECT")
    return int(masque.sum())


def souder(obj, distance: float = 0.0001) -> None:
    """Soude les sommets dédoublés le long des coutures d'UV (sans quoi le maillage n'est pas fermé)."""
    activer(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=distance)
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")


def booleen(obj, outil, operation: str, recoupements: bool = False) -> None:
    """Opération booléenne exacte (les deux maillages sont fermés).

    recoupements : à activer quand le maillage se recoupe lui-même (le manteau traverse la chemise
    et le pantalon). Sans cela, l'union de l'extérieur laissait 335 arêtes non conformes.
    """
    activer(obj)
    mod = obj.modifiers.new("BOOLEEN", "BOOLEAN")
    mod.operation = operation
    mod.object = outil
    mod.solver = "EXACT"
    mod.use_self = recoupements
    bpy.ops.object.modifier_apply(modifier=mod.name)


def placer_tete(src_tete, nom: str):
    """Copie de la tête source, descendue et avancée à sa place sur le corps (transformations appliquées)."""
    tete = copie(src_tete, nom)
    tete.location = (0.0, AVANCE_TETE, -DESCENTE_TETE)
    activer(tete)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return tete


def greffer(src_corps, src_tete, nom: str, tris_corps: int = 220000, tris_tete: int = 120000,
            recoupements: bool = False) -> dict:
    """Corps sans son ancienne tête + nouvelle tête, réunis en un seul maillage fermé.

    Renvoie le maillage greffé (GREFFE_<nom>, à 1,75 m) et les deux sources coupées, à la même
    échelle, qui servent ensuite à cuire la couleur (CUIT_corps_<nom>, CUIT_tete_<nom>).
    """
    co_c = coords_monde(src_corps)
    col = ligne_du_col(co_c, couleurs_sommets(src_corps), 1.34, 1.52)
    toit = toit_du_corps(col)
    # 1) Sources coupées, en pleine définition, pour la cuisson de la couleur (ouvertes : sans bouchon)
    cuit_corps = copie(src_corps, f"CUIT_corps_{nom}")
    supprimer_sommets(cuit_corps, co_c[:, 2] > hauteur_toit(toit, co_c[:, 1]) + 0.002)
    cuit_tete = placer_tete(src_tete, f"CUIT_tete_{nom}")
    co_t = coords_monde(cuit_tete)
    supprimer_sommets(cuit_tete, co_t[:, 2] < hauteur_toit(toit, co_t[:, 1]) - RECOUVREMENT - 0.002)
    # 2) Copies allégées et fermées, découpées par deux emporte-pièces, puis réunies
    corps = copie(src_corps, f"GREFFE_{nom}")
    corps.data.materials.clear()
    souder(corps)
    reduire(corps, tris_corps)
    tete = placer_tete(src_tete, f"TMP_tete_{nom}")
    tete.data.materials.clear()
    souder(tete)
    reduire(tete, tris_tete)
    k_corps = prisme("TMP_prisme_corps", toit)
    k_tete = prisme("TMP_prisme_tete", toit, -RECOUVREMENT)
    # Recoupements résolus sur le corps seulement : la tête, à 120 000 triangles, reste fermée et se
    # découpe proprement (à 100 000, la décimation ouvrait 4 arêtes et la coupe en laissait 261).
    booleen(corps, k_corps, "INTERSECT", recoupements)
    booleen(tete, k_tete, "DIFFERENCE")
    booleen(corps, tete, "UNION")
    for tmp in (tete, k_corps, k_tete):
        bpy.data.objects.remove(tmp, do_unlink=True)
    # 3) Remise à 1,75 m : la tête plus basse a raccourci le personnage
    haut = float(coords_monde(corps)[:, 2].max())
    k = HAUTEUR_AVATAR / haut
    for obj in (corps, cuit_corps, cuit_tete):
        obj.scale = (k, k, k)
        activer(obj)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    ranger(cuit_corps, "SRC")
    ranger(cuit_tete, "SRC")
    for obj in (cuit_corps, cuit_tete):
        obj.hide_render = True
    info = {"col": col, "toit": [[round(y, 4), round(z, 4)] for y, z in toit], "echelle_finale": round(k, 5),
            "hauteur_avant_echelle": round(haut, 4), "topologie": topologie(corps)}
    corps["greffe"] = json.dumps(info)
    return {"objet": corps, "cuit_corps": cuit_corps, "cuit_tete": cuit_tete, "info": info}


# ---------- après l'union : nettoyage, jonction, repères, décimation ----------

from mathutils import kdtree


def toit_final(info: dict) -> list:
    """Profil de coupe du corps à l'échelle finale (après la remise à 1,75 m)."""
    k = info["echelle_finale"]
    return [(y * k, z * k) for y, z in info["toit"]]


def nettoyer_union(obj) -> dict:
    """Soude les sommets confondus, retire les faces dégénérées et referme les petits trous de l'union."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.00005)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.00001)
    bords = [e for e in bm.edges if e.is_boundary]
    if bords:
        bmesh.ops.holes_fill(bm, edges=bords, sides=16)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    return topologie(obj)


def lisser_jonction(obj, cuit_corps, toit: list, iterations: int = 12) -> int:
    """Adoucit la marche entre les deux cous : lissage des sommets de peau autour de la coupe.

    Le col ne bouge pas : un sommet collé au tissu du corps source (chemise ou manteau) reste en place.
    """
    co_s = coords_monde(cuit_corps)
    idx = np.flatnonzero((np.abs(co_s[:, 0]) < 0.16) & (co_s[:, 2] > 1.38) & (co_s[:, 2] < 1.56))
    tissu = ~est_peau_rvb(couleurs_sommets(cuit_corps)[idx])  # chemise, manteau : tout ce qui n'est pas de la peau
    arbre = kdtree.KDTree(len(idx))
    for n, i in enumerate(idx):
        arbre.insert(co_s[i], n)
    arbre.balance()
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    choisis = []
    for v in bm.verts:
        if abs(v.co.x) > 0.13:
            continue
        zt = float(hauteur_toit(toit, np.array([v.co.y]))[0])
        if zt - RECOUVREMENT - 0.008 < v.co.z < zt + 0.012:
            _, n, dist = arbre.find(v.co)
            if dist > 0.004 or not tissu[n]:
                choisis.append(v)
    for _ in range(iterations):
        bmesh.ops.smooth_vert(bm, verts=choisis, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(obj.data)
    bm.free()
    return len(choisis)


def reperes_tete_finale(cuit_tete) -> dict:
    """Repères de la nouvelle tête, à l'échelle finale : profil, iris, bouche, oreilles.

    Ils servent à la texture grise (iris, moustache, barbe peints) et à la version B (bouche descendue).
    """
    co = coords_monde(cuit_tete)
    haut = float(co[:, 2].max())
    rep = reperes_profil(co, haut - 0.33, haut - 0.13)
    c = couleurs_sommets(cuit_tete, 4096)
    lum = 0.2126 * c[:, 0] + 0.7152 * c[:, 1] + 0.0722 * c[:, 2]
    peau = est_peau_rvb(c)
    bz, by = rep["bout_nez"]
    # Iris : ni peau, ni blanc de l'œil, ni cils ; de part et d'autre du nez, sous les sourcils
    devant = co[:, 1] < by + 0.06
    iris = devant & ~peau & (lum > 55) & (lum < 175) & (co[:, 2] > bz + 0.022) & (co[:, 2] < bz + 0.050)
    rep["iris"] = {}
    for nom, signe in (("gauche", 1), ("droite", -1)):
        m = iris & (signe * co[:, 0] > 0.018) & (signe * co[:, 0] < 0.055)
        rep["iris"][nom] = [round(float(v), 4) for v in np.median(co[m], axis=0)] + [int(m.sum())]
    # Ouverture de chaque œil (blanc et iris) : centre, largeur et hauteur. L'iris généré regarde un peu
    # de côté : on le repeint au centre de l'ouverture pour un regard droit.
    globe = devant & ~peau & (lum > 55) & (co[:, 2] > bz + 0.022) & (co[:, 2] < bz + 0.052)
    rep["oeil"] = {}
    for nom, signe in (("gauche", 1), ("droite", -1)):
        m = globe & (signe * co[:, 0] > 0.012) & (signe * co[:, 0] < 0.062)
        # Milieu de l'ouverture d'après ses bords (coins de l'œil, paupières), pas d'après son centre
        # de gravité : le blanc, plus large côté nez, tirait le centre vers l'intérieur.
        x0, x1 = np.percentile(co[m, 0], [2, 98])
        z0, z1 = np.percentile(co[m, 2], [3, 97])
        rep["oeil"][nom] = [round(float((x0 + x1) / 2), 4), round(float(np.median(co[m, 1])), 4),
                            round(float((z0 + z1) / 2), 4), round(float(x1 - x0), 4), round(float(z1 - z0), 4)]
    # Iris à peindre : même hauteur et même écart à l'axe du visage pour les deux yeux (regard droit)
    (xg, _, zg, _, _), (xd, _, zd, _, _) = rep["oeil"]["gauche"], rep["oeil"]["droite"]
    axe, demi_ecart, z_iris = (xg + xd) / 2, (xg - xd) / 2, (zg + zd) / 2
    rep["iris_peint"] = {"gauche": [round(axe + demi_ecart, 4), round(z_iris, 4)],
                         "droite": [round(axe - demi_ecart, 4), round(z_iris, 4)]}
    # Bouche : hauteur entre les deux lèvres, demi-largeur lue sur le rouge des lèvres
    z_bouche = (rep["levre_haut"][0] + rep["levre_bas"][0]) / 2
    rouge = c[:, 0] - (c[:, 1] + c[:, 2]) / 2
    joues = devant & peau & (np.abs(co[:, 2] - (bz - 0.005)) < 0.01) & (np.abs(co[:, 0]) > 0.03) & (np.abs(co[:, 0]) < 0.05)
    levres = devant & (np.abs(co[:, 2] - z_bouche) < 0.004) & (rouge > float(np.median(rouge[joues])) + 10)
    rep["bouche_z"] = round(z_bouche, 4)
    rep["demi_bouche"] = round(float(np.percentile(np.abs(co[levres, 0]), 98)), 4) if levres.sum() > 30 else None
    # Oreilles : peau qui dépasse sur les côtés, derrière le visage
    cote = (np.abs(co[:, 0]) > 0.5 * float(np.abs(co[:, 0]).max()) + 0.04) & peau & (co[:, 2] > bz - 0.04) & (co[:, 2] < bz + 0.06)
    rep["oreille_y_avant"] = round(float(np.percentile(co[cote, 1], 2)), 4)
    rep["oreille_y"] = [round(float(np.percentile(co[cote, 1], 2)), 4), round(float(np.percentile(co[cote, 1], 98)), 4)]
    rep["oreille_z"] = [round(float(np.percentile(co[cote, 2], 2)), 4), round(float(np.percentile(co[cote, 2], 98)), 4)]
    rep["demi_largeur_tete"] = round(float(np.abs(co[:, 0]).max()), 4)
    return rep


def groupe_details(obj, zones: list) -> str:
    """Groupe de sommets protégé à la décimation : un ovale de face par zone (bord en fondu).

    zones : liste de (centre (x, y, z), demi-largeur, demi-hauteur), en mètres. Yeux : 34 × 15 mm ;
    sans protection, la décimation laissait un bord de paupière en quelques segments, qui rognait
    l'iris en biais. Bouche : les lèvres et le creux au-dessus gardent leur dessin.
    """
    nom = "DETAILS_PROTEGES"
    ancien = obj.vertex_groups.get(nom)
    if ancien:
        obj.vertex_groups.remove(ancien)
    groupe = obj.vertex_groups.new(name=nom)
    co = np.empty(len(obj.data.vertices) * 3)
    obj.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    poids = np.zeros(len(co))
    for (cx, cy, cz), demi_largeur, demi_hauteur in zones:
        ovale = np.hypot((co[:, 0] - cx) / demi_largeur, (co[:, 2] - cz) / demi_hauteur)
        # poids 1 dans l'ovale, puis fondu jusqu'à 1,4 fois sa taille ; devant seulement (3 cm autour)
        poids = np.maximum(poids, np.clip((1.4 - ovale) / 0.4, 0.0, 1.0) * (np.abs(co[:, 1] - cy) < 0.03))
    for i in np.flatnonzero(poids > 0):
        groupe.add([int(i)], float(poids[i]), "REPLACE")
    return nom


def decimer_greffe(obj, z_cou: float, cible: int = 25000, tete_visee: int = 9800, details: list | None = None,
                   pre_passe: int | None = None) -> dict:
    """Décimation en deux passes, comme à l'étape D, en visant la même part de triangles pour la tête.

    La première passe (uniforme, yeux et bouche protégés : `details`, voir groupe_details) est ajustée jusqu'à ce que la tête ait environ
    `tete_visee` triangles ; la seconde ne réduit que le corps, tête protégée.
    `pre_passe` : réduction uniforme préalable de tout le maillage. Sans elle, les yeux protégés
    gardent la finesse de la source et prennent 2 000 triangles à eux seuls.
    """
    if pre_passe:
        reduire(obj, pre_passe)
    if "TETE_PROTEGEE" not in obj.vertex_groups:
        groupe_tete(obj, z_cou)
    protege = groupe_details(obj, details) if details else None
    depart = obj.data.copy()
    passe, essais = int(1.8 * cible), []
    for _ in range(5):
        obj.data = depart.copy()
        reduire(obj, passe, protege)
        r = repartition(obj, z_cou)
        essais.append((passe, r["tete"]))
        if abs(r["tete"] - tete_visee) < 0.06 * tete_visee:
            break
        passe = int(passe * tete_visee / max(r["tete"], 1))
    n = reduire(obj, cible, "TETE_PROTEGEE")
    activer(obj)
    bpy.ops.object.shade_smooth()
    if "NORMALES" not in obj.modifiers:
        wn = obj.modifiers.new("NORMALES", "WEIGHTED_NORMAL")
        wn.keep_sharp = True
    bpy.data.meshes.remove(depart)
    res = repartition(obj, z_cou)
    res["essais_premiere_passe"] = essais
    if protege:
        res["sommets_proteges"] = sum(1 for v in obj.data.vertices if any(g.group == obj.vertex_groups[protege].index for g in v.groups))
        obj.vertex_groups.remove(obj.vertex_groups[protege])
    return res


# ---------- version B : bouche descendue ----------

def descendre_bouche(obj, rep: dict, delta: float) -> int:
    """Descend les lèvres de `delta` mètres, sans toucher au nez ni au dessous du menton.

    Les lèvres descendent d'un bloc ; le dessus de la lèvre (entre la base du nez et la lèvre)
    s'allonge et le menton se tasse d'autant. L'effet s'efface sur les côtés (joues) et vers
    l'arrière (mâchoire, oreilles). La texture suit les sommets : rien à recuire pour comparer.
    """
    me = obj.data
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    x, y, z = np.abs(co[:, 0]), co[:, 1], co[:, 2]
    z_nez, z_haut, z_bas = rep["base_nez"][0], rep["levre_haut"][0], rep["levre_bas"][0]
    z_fixe = rep["dessous_menton"][0] - 0.005

    def lisse(a, b, v):
        t = np.clip((v - a) / (b - a), 0.0, 1.0)
        return t * t * (3 - 2 * t)

    monte = np.clip((z_nez - z) / (z_nez - z_haut), 0.0, 1.0)  # 0 à la base du nez, 1 à la lèvre du haut
    descend = lisse(z_fixe, z_bas, z)                          # 1 à la lèvre du bas, 0 sous le menton
    hauteur = np.where(z >= z_haut, monte, descend)
    demi = (rep.get("demi_bouche") or 0.029) + 0.008
    cotes = 1 - lisse(demi, 0.075, x)
    avant = 1 - lisse(rep["bout_nez"][1] + 0.055, rep["bout_nez"][1] + 0.095, y)
    poids = hauteur * cotes * avant
    co[:, 2] -= delta * poids
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    return int((poids > 0.01).sum())


# ---------- yeux ----------

def ouvrir_yeux(obj, rep: dict, cible: float = 0.012, bas: float = 0.0005) -> int:
    """Amène les deux yeux à la même ouverture (`cible`, entre les deux paupières) : regard moins endormi.

    Mesuré sur la tête générée : 10,2 mm à gauche et 11,5 mm à droite, pour 32,5 mm de large. La
    paupière du bas descend de `bas`, celle du haut monte du reste (3 mm au plus). Le déplacement
    est maximal au milieu de l'œil et nul aux coins ; il s'efface vers le sourcil et vers le centre
    de l'œil. L'essentiel de l'air endormi venait de la texture (une bande sombre sous la paupière) :
    l'œil est repeint ensuite dans texture-grise.py.
    """
    me = obj.data
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    x, y, z = co[:, 0], co[:, 1], co[:, 2]

    def lisse(a, b, v):
        t = np.clip((v - a) / (b - a), 0.0, 1.0)
        return t * t * (3 - 2 * t)

    avant = 1 - lisse(rep["bout_nez"][1] + 0.060, rep["bout_nez"][1] + 0.085, y)
    total = np.zeros(len(co))
    for cote in ("gauche", "droite"):
        cx, _, cz, largeur, hauteur = rep["oeil"][cote]
        z_haut, z_bas = cz + hauteur / 2, cz - hauteur / 2
        leve = float(np.clip(cible - hauteur - bas, 0.0, 0.003))  # l'œil le moins ouvert monte le plus
        arc = np.clip(1 - ((x - cx) / (0.55 * largeur)) ** 2, 0.0, 1.0)
        monte = lisse(cz - 0.001, z_haut, z) * (1 - lisse(z_haut, z_haut + 0.013, z))
        descend = lisse(z_bas - 0.008, z_bas, z) * (1 - lisse(z_bas, cz + 0.001, z))
        total += (leve * monte - bas * descend) * arc * avant
    co[:, 2] += total
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    return int((np.abs(total) > 0.0001).sum())

