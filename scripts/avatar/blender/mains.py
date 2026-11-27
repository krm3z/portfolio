"""Phase 02 · vraies mains, greffées après la décimation (exécuté DANS Blender, chargé par chaine.py).

Kerem, 26/11/2026 (prompts/02-mains-reelles.md) : les moufles faites de primitives sont abandonnées
(« des palettes plates et longues »). La main vient du pack Human Base Meshes de Blender Studio,
v1.4.1, licence CC0 (asset « Hand - Stylized », Julien Kaspar) : paume, articulations, doigts
séparés. Source, licence et empreinte : blender/sources.json.

1. preparer_main() : l'asset (une main droite) passe dans le repère de la main, à l'échelle des
   mains de Kerem (18,5 cm du pli du poignet au bout du majeur, 8,5 cm de large à la paume), doigts
   un peu écartés, haut du poignet un peu élargi vers l'avant-bras.
2. greffer_mains() : la peau de la main générée est retirée jusqu'au bord de la manche ; la nouvelle
   main sort de l'intérieur de la manche ; une bande de triangles relie le bord de la manche au bord
   de la main (l'intérieur du revers, couleur du tissu). Même opération sur la source de la couleur,
   avec la même main : la cuisson la trouve au même endroit.

La greffe se fait après la décimation : celle-ci aurait cassé les boucles des doigts, utiles au rig.
Les mains générées étaient trapues (poignet de 8,8 cm, aussi large que le revers) ; à la taille des
mains de Kerem, le poignet (5,2 cm au pli) ne remplit plus le revers : il sort donc de la manche.
"""

import math
from pathlib import Path

from mathutils import kdtree

exec(open(r"C:/dev/portfolio/scripts/avatar/blender/formes.py", encoding="utf-8").read())

PACK = Path(r"C:/dev/portfolio/blender/source/human-base-meshes/human-base-meshes-bundle-v1.4.1"
            r"/human_base_meshes_bundle.blend")
ASSET_MAIN = "Hand - Stylized "  # nom exact dans le pack (espace final compris)

# Mesures de l'asset (26/11/2026, coupes perpendiculaires aux doigts). Repère de l'asset : doigts vers
# -Z, paume vers +Y, pouce vers +X, soit une main droite.
ASSET_PLI_Z = -0.030           # m : pli du poignet ; juste en dessous, la section s'élargit (base du pouce)
ASSET_BOUT_MAJEUR_Z = -0.2347  # m : bout du majeur, le point le plus bas
ASSET_LARGEUR_PAUME = 0.0915   # m : paume aux articulations, sans le pouce (stable de z = -10 à -13,5 cm)
ASSET_PALMURE_Z = -0.138       # m : les doigts se séparent juste en dessous
ASSET_DOIGTS_SEPARES_Z = -0.146  # m : plus bas, chaque doigt est un morceau à part
# Limites entre les doigts en x (m) : auriculaire | annulaire | majeur | index | pouce
ASSET_LIMITES_X = (-0.0265, -0.0025, 0.021, 0.050)

LONGUEUR_MAIN = 0.185    # m : mains de Kerem, du pli du poignet au bout du majeur
LARGEUR_PAUME = 0.085    # m : mains de Kerem
POIGNET_VISIBLE = 0.018  # m entre le bord de la manche et le pli du poignet
RETRAIT = 0.006          # m : le bord de la main entre dans la manche, l'intérieur du revers le cache
ELARGISSEMENT = 1.15     # le poignet s'élargit vers l'avant-bras : 5,2 cm au pli, 6 cm dans la manche
# Doigts un peu écartés (degrés, vers le pouce si positif) : auriculaire, annulaire, majeur, index, pouce
ECARTS = (-5.0, -2.0, 1.0, 4.0, 0.0)
COUPE_MAIN = 0.02        # m après le début de la peau : là où l'on prend la couleur de la peau (dos de la main)


def repere_main(p: dict) -> dict:
    """Repère de la main : axe de l'avant-bras, normale de la paume (vers la cuisse), côté du pouce (devant)."""
    a = np.array(p["axe"], dtype=float)
    signe = p["signe"]
    u = np.array([-signe, 0.0, 0.0]) - a * (-signe * a[0])  # vers le corps : la paume regarde la cuisse
    u /= np.linalg.norm(u)
    w = np.cross(a, u)
    if w[1] > 0:  # le pouce est devant (le personnage regarde -Y)
        w = -w
    origine = np.array(p["origine"], dtype=float)
    t_coupe = p["t0"] + COUPE_MAIN
    return {"a": a, "u": u, "w": w, "signe": signe, "origine": origine, "t0": p["t0"], "t_coupe": t_coupe,
            "point": origine + a * t_coupe}


def region_main(co: np.ndarray, r: dict, marge: float = 0.03) -> np.ndarray:
    t = (co - r["origine"]) @ r["a"]
    ecart = np.linalg.norm((co - r["origine"]) - np.outer(t, r["a"]), axis=1)
    return (r["signe"] * co[:, 0] > 0.2) & (ecart < 0.10) & (t > r["t_coupe"] - marge)


def uv_de_peau(cuit_corps, r: dict) -> tuple:
    """UV d'un point de peau sur le dos de la main générée : la nouvelle main de la source y prend sa couleur."""
    me = cuit_corps.data
    co = coords_monde(cuit_corps)
    peau = est_peau_rvb(couleurs_sommets(cuit_corps))
    cible = r["point"] + r["a"] * 0.04 - r["u"] * 0.03
    candidats = np.flatnonzero(region_main(co, r, 0.0) & peau)
    i = int(candidats[np.argmin(np.linalg.norm(co[candidats] - cible, axis=1))])
    for boucle in me.loops:
        if boucle.vertex_index == i:
            return tuple(me.uv_layers.active.data[boucle.index].uv)
    raise ValueError("pas d'UV de peau sur la main")


def anneau_ordonne(aretes: list) -> list:
    """Sommets d'une boucle fermée, dans l'ordre, à partir de ses arêtes.

    Le parcours s'arrête au premier sommet déjà vu : si deux boucles se touchent en un sommet, il ne
    tourne pas sans fin (l'appelant compare alors le nombre de sommets au nombre d'arêtes).
    """
    voisins = {}
    for e in aretes:
        a, b = e.verts
        voisins.setdefault(a, []).append(b)
        voisins.setdefault(b, []).append(a)
    depart = next(iter(voisins))
    ordre, vus, precedent, courant = [depart], {depart}, None, depart
    while True:
        suivants = [v for v in voisins[courant] if v is not precedent]
        if not suivants or suivants[0] in vus:
            break
        precedent, courant = courant, suivants[0]
        ordre.append(courant)
        vus.add(courant)
    return ordre


# ---------- 1. la main du pack, préparée une fois par avatar ----------

def charger_main():
    """L'asset du pack, ajouté une seule fois : copie locale, sans script ni pilote, licence vérifiée."""
    obj = bpy.data.objects.get("HBM_main")
    if obj:
        return obj
    with bpy.data.libraries.load(str(PACK), link=False, assets_only=True) as (src, dst):
        dst.objects = [ASSET_MAIN]
    obj = dst.objects[0]
    if not obj.asset_data or obj.asset_data.license != "CC0":
        raise ValueError("licence de l'asset inattendue : " + (obj.asset_data.license if obj.asset_data else "aucune"))
    obj.name = "HBM_main"
    obj.animation_data_clear()  # deux pilotes orphelins d'un ancien rig (masques des bras et des jambes)
    for m in list(obj.modifiers):
        obj.modifiers.remove(m)
    return obj


def triangles_maillage(me) -> int:
    return sum(len(p.vertices) - 2 for p in me.polygons)


def decimer_main(me, tris_vises: int):
    """Main de l'extérieur : moins de triangles (décimation par fusion d'arêtes, bord du poignet gardé)."""
    obj = bpy.data.objects.new("TMP_main_decimee", me)
    bpy.context.scene.collection.objects.link(obj)
    mod = obj.modifiers.new("DECIMATE", "DECIMATE")
    mod.ratio = tris_vises / max(triangles_maillage(me), 1)
    nouveau = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.meshes.remove(me)
    nouveau.name = "TMP_main_preparee"
    return nouveau


def mesures_main(me) -> dict:
    """Longueur (pli du poignet → bout du majeur), largeur de la paume sans le pouce, triangles."""
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    # Paume aux articulations (z = -11,5 à -12,6 cm dans l'asset) : le pouce y est déjà détaché, au-delà de x = 5 cm
    paume = (co[:, 0] > 0.080) & (co[:, 0] < 0.090)
    sans_pouce = paume & (co[:, 2] < ASSET_LIMITES_X[3] * LARGEUR_PAUME / ASSET_LARGEUR_PAUME)
    return {"longueur_cm": round(float(co[:, 0].max()) * 100, 2),
            "largeur_paume_cm": round(float(np.ptp(co[sans_pouce, 2])) * 100, 2),
            "triangles": triangles_maillage(me), "sommets": len(me.vertices)}


def doigt_de_chaque_sommet(bm, co: np.ndarray) -> np.ndarray:
    """Numéro du doigt (0 auriculaire … 4 pouce) de chaque sommet de l'asset.

    Sous la palmure, chaque doigt est un morceau séparé : tout le morceau prend le doigt de son centre.
    Classer sommet par sommet selon x coupait le bout du majeur, qui penche vers l'index.
    """
    limites = np.array(ASSET_LIMITES_X)
    doigt = np.searchsorted(limites, co[:, 0])
    bas = co[:, 2] < ASSET_DOIGTS_SEPARES_Z
    bm.verts.ensure_lookup_table()
    vus = set()
    for graine in np.flatnonzero(bas):
        if int(graine) in vus:
            continue
        morceau, pile = [int(graine)], [int(graine)]
        vus.add(int(graine))
        while pile:
            v = bm.verts[pile.pop()]
            for e in v.link_edges:
                k = e.other_vert(v).index
                if bas[k] and k not in vus:
                    vus.add(k)
                    morceau.append(k)
                    pile.append(k)
        doigt[morceau] = np.searchsorted(limites, co[morceau, 0].mean())
    return doigt


def preparer_main(tris_vises: int | None = None):
    """Main droite dans son repère : x vers le bout des doigts (0 au pli du poignet), y vers la paume,
    z vers le pouce. Renvoie le maillage et ses mesures."""
    asset = charger_main()
    s_l = LONGUEUR_MAIN / (ASSET_PLI_Z - ASSET_BOUT_MAJEUR_Z)
    s_w = LARGEUR_PAUME / ASSET_LARGEUR_PAUME
    bm = bmesh.new()
    bm.from_mesh(asset.data)
    # Le haut de l'avant-bras de l'asset part : le bord de la main sera caché dans la manche
    z_bord = ASSET_PLI_Z + (POIGNET_VISIBLE + RETRAIT) / s_l
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-7,
                           plane_co=(0.0, 0.0, z_bord), plane_no=(0.0, 0.0, 1.0), clear_outer=True)
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    co = np.array([v.co[:] for v in bm.verts])
    pli = np.abs(co[:, 2] - ASSET_PLI_Z) < 0.004
    xc = (co[pli, 0].min() + co[pli, 0].max()) / 2
    yc = (co[pli, 1].min() + co[pli, 1].max()) / 2
    s = ASSET_PLI_Z - co[:, 2]            # vers le bout des doigts
    pu, pw = co[:, 1] - yc, co[:, 0] - xc  # vers la paume, vers le pouce
    # Doigts un peu écartés : chaque doigt pivote à sa base, d'un cisaillement doux, nul au-dessus de la palmure
    s_pivot = ASSET_PLI_Z - ASSET_PALMURE_Z - 0.003
    angle = np.radians(np.array(ECARTS))[doigt_de_chaque_sommet(bm, co)]
    pw = pw + np.tan(angle) * np.maximum(s - s_pivot, 0.0) * lisse(s_pivot, s_pivot + 0.012, s)
    # Échelle des mains de Kerem : longueur le long des doigts ; largeur et épaisseur ensemble
    S, U, W = s * s_l, pu * s_w, pw * s_w
    # Au-dessus du pli, le poignet s'élargit un peu vers l'avant-bras (jusqu'au bord, dans la manche)
    k = 1 + (ELARGISSEMENT - 1) * lisse(0.0, -(POIGNET_VISIBLE + RETRAIT), S)
    U, W = U * k, W * k
    for v, x, y, z in zip(bm.verts, S, U, W):
        v.co = (float(x), float(y), float(z))
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new("TMP_main_preparee")
    bm.to_mesh(me)
    bm.free()
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    if tris_vises:
        me = decimer_main(me, tris_vises)
    return me, mesures_main(me)


# ---------- 2. la greffe ----------

def classeur_peau(cuit_corps) -> tuple:
    """Peau ou non, et couleur, pour n'importe quel point : sommet le plus proche de la source de la couleur.

    À construire avant toute coupe de la source (la main générée y est encore)."""
    co = coords_monde(cuit_corps)
    couleurs = couleurs_sommets(cuit_corps)
    arbre = kdtree.KDTree(len(co))
    for i, p in enumerate(co):
        arbre.insert(p, i)
    arbre.balance()
    return arbre, est_peau_rvb(couleurs), couleurs


def retirer_peau(bm, r: dict, classeur: tuple) -> int:
    """Retire la peau de la main générée, du bout des doigts au bord de la manche.

    Toute face qui touche un sommet de peau part : le bord restant est entièrement sur le tissu.
    """
    arbre, peau_src, _ = classeur
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()  # la main d'un premier côté a pu être ajoutée
    co = np.array([v.co[:] for v in bm.verts])
    t = (co - r["origine"]) @ r["a"]
    ecart = np.linalg.norm((co - r["origine"]) - np.outer(t, r["a"]), axis=1)
    zone = (r["signe"] * co[:, 0] > 0.2) & (ecart < 0.10) & (t > r["t0"] - 0.01)
    # La source de la couleur garde des sommets dédoublés le long des coutures d'UV : soudés dans la zone
    n_avant = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=[bm.verts[i] for i in np.flatnonzero(zone)], dist=1e-6)
    if len(bm.verts) != n_avant:
        bm.verts.ensure_lookup_table()
        bm.verts.index_update()
        co = np.array([v.co[:] for v in bm.verts])
        t = (co - r["origine"]) @ r["a"]
        ecart = np.linalg.norm((co - r["origine"]) - np.outer(t, r["a"]), axis=1)
        zone = (r["signe"] * co[:, 0] > 0.2) & (ecart < 0.10) & (t > r["t0"] - 0.01)
    peau = np.zeros(len(co), dtype=bool)
    for i in np.flatnonzero(zone):
        peau[i] = peau_src[arbre.find(co[i])[1]]
    candidats = np.flatnonzero(zone)
    depart = int(candidats[np.argmax(t[candidats])])  # bout de la main générée
    if not peau[depart]:
        raise ValueError("le bout de la main générée n'est pas reconnu comme de la peau")
    vus, pile = {depart}, [depart]
    while pile:  # la peau d'un seul tenant depuis le bout de la main
        v = bm.verts[pile.pop()]
        for e in v.link_edges:
            k = e.other_vert(v).index
            if k not in vus and zone[k] and peau[k]:
                vus.add(k)
                pile.append(k)
    faces = {f for k in vus for f in bm.verts[k].link_faces}
    bmesh.ops.delete(bm, geom=list(faces), context="FACES")
    supprimer_ilots(bm, r)
    r["peau_retiree"] = len(vus)
    return len(vus)


def bord_de_manche(bm, r: dict, essais: int = 3) -> list:
    """Sommets du bord de la manche, dans l'ordre, après le retrait de la peau.

    Si le bord se pince (un sommet porte plus de deux arêtes de bord), les faces de ce sommet côté
    main partent et l'on recommence : le bord doit être une boucle simple pour y coudre la main.
    """
    for _ in range(essais + 1):
        bord = [e for e in bm.edges if e.is_boundary and zone_de(e, r)]
        boucles = grouper_aretes(bord)
        boucle = max(boucles, key=len)
        ordre = anneau_ordonne(list(boucle))
        if len(ordre) == len(boucle):
            r["boucles_au_bord"] = len(boucles)
            return ordre
        pinces = {v for e in boucle for v in e.verts if sum(1 for f in v.link_edges if f.is_boundary) > 2}
        a_retirer = set()
        for v in pinces:
            t_v = (np.array(v.co[:]) - r["origine"]) @ r["a"]
            a_retirer |= {f for f in v.link_faces
                          if (np.array(f.calc_center_median()[:]) - r["origine"]) @ r["a"] > t_v}
        r["pinces_reparees"] = r.get("pinces_reparees", 0) + len(pinces)
        bmesh.ops.delete(bm, geom=list(a_retirer), context="FACES")
    raise ValueError(f"bord de la manche irrégulier : {len(ordre)} sommets pour {len(boucle)} arêtes")


def zone_de(e, r: dict) -> bool:
    p = (np.array(e.verts[0].co[:]) + np.array(e.verts[1].co[:])) / 2
    t = (p - r["origine"]) @ r["a"]
    ecart = np.linalg.norm((p - r["origine"]) - t * r["a"])
    return r["signe"] * p[0] > 0.2 and ecart < 0.10 and t > r["t0"] - 0.05


def grouper_aretes(aretes: list) -> list:
    """Arêtes de bord regroupées en boucles (morceaux reliés par leurs sommets)."""
    restants, groupes = set(aretes), []
    while restants:
        graine = restants.pop()
        groupe, pile = {graine}, [graine]
        while pile:
            e = pile.pop()
            for v in e.verts:
                for f in v.link_edges:
                    if f in restants:
                        restants.discard(f)
                        groupe.add(f)
                        pile.append(f)
        groupes.append(groupe)
    return groupes


def supprimer_ilots(bm, r: dict, taille_max: int = 300) -> int:
    """Petits morceaux laissés dans la main (plis sombres pris pour du tissu) : retirés.

    Un morceau n'est retiré que s'il est entièrement au-delà du début de la peau et ne touche rien
    d'autre : un pan de manteau voisin, relié au reste du corps, ne bouge jamais.
    """
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    co = np.array([v.co[:] for v in bm.verts])
    t = (co - r["origine"]) @ r["a"]
    ecart = np.linalg.norm((co - r["origine"]) - np.outer(t, r["a"]), axis=1)
    dedans = (r["signe"] * co[:, 0] > 0.2) & (ecart < 0.10) & (t > r["t0"] + 0.005)
    vus, a_retirer = set(), []
    for graine in np.flatnonzero(dedans):
        if int(graine) in vus:
            continue
        morceau, pile, ferme = {int(graine)}, [int(graine)], True
        vus.add(int(graine))
        while pile:
            v = bm.verts[pile.pop()]
            for e in v.link_edges:
                k = e.other_vert(v).index
                if not dedans[k]:
                    ferme = False
                elif k not in vus:
                    vus.add(k)
                    morceau.add(k)
                    pile.append(k)
        if ferme and len(morceau) < taille_max:
            a_retirer.extend(morceau)
    if a_retirer:  # tout d'un coup, à la fin : les indices restent justes pendant la recherche
        bmesh.ops.delete(bm, geom=[bm.verts[k] for k in a_retirer], context="VERTS")
    r["ilots_retires"] = len(a_retirer)
    return len(a_retirer)


def centre_de_boucle(p: np.ndarray) -> np.ndarray:
    """Centre d'une boucle, pondéré par la longueur des arêtes (insensible aux sommets serrés)."""
    longueurs = np.linalg.norm(np.roll(p, -1, axis=0) - p, axis=1)
    poids = (longueurs + np.roll(longueurs, 1)) / 2
    return (p * poids[:, None]).sum(axis=0) / poids.sum()


def poser_main(me_locale, r: dict, bord: np.ndarray):
    """La main dans le repère du poignet : sort du centre de la manche, paume vers la cuisse, pouce devant."""
    a, u, w = r["a"], r["u"], r["w"]
    pli = centre_de_boucle(bord) + a * POIGNET_VISIBLE
    co = np.empty(len(me_locale.vertices) * 3)
    me_locale.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    monde = pli + np.outer(co[:, 0], a) + np.outer(co[:, 1], u) + np.outer(co[:, 2], w)
    me = me_locale.copy()
    me.name = f"TMP_main_{r['signe']:+d}"
    me.vertices.foreach_set("co", monde.ravel())
    me.update()
    return me


def angles_dans_le_plan(verts: list, r: dict) -> np.ndarray:
    p = np.array([v.co[:] for v in verts])
    c = centre_de_boucle(p)
    return np.arctan2((p - c) @ r["w"], (p - c) @ r["u"])


def tourner_dans_le_sens(verts: list, r: dict) -> list:
    """Boucle dans le sens des angles croissants (autour de l'axe), à partir de l'angle le plus proche de 0."""
    th = angles_dans_le_plan(verts, r)
    sens = np.sum(np.sin(np.roll(th, -1) - th))  # > 0 : angles croissants
    if sens < 0:
        verts, th = verts[::-1], th[::-1]
    i0 = int(np.argmin(np.abs(th)))
    return verts[i0:] + verts[:i0]


def sens_coherent(face, arete) -> bool:
    """Deux faces sur une arête : elles doivent la parcourir en sens opposés."""
    boucles = list(arete.link_loops)
    if len(boucles) != 2:
        return True
    nouvelle = next(l for l in boucles if l.face is face)
    voisine = next(l for l in boucles if l.face is not face)
    return nouvelle.vert is not voisine.vert


def relier(bm, bord: list, anneau: list, r: dict) -> list:
    """Bande de triangles entre le bord de la manche et le bord de la main, dans l'ordre des angles."""
    A, B = tourner_dans_le_sens(bord, r), tourner_dans_le_sens(anneau, r)
    ta, tb = np.unwrap(angles_dans_le_plan(A, r)), np.unwrap(angles_dans_le_plan(B, r))
    ta, tb = np.append(ta, ta[0] + 2 * math.pi), np.append(tb, tb[0] + 2 * math.pi)
    na, nb = len(A), len(B)
    i = j = 0
    faces = []
    while i < na or j < nb:
        avance_a = j >= nb or (i < na and ta[i + 1] <= tb[j + 1])
        if avance_a:
            faces.append(bm.faces.new((A[i % na], A[(i + 1) % na], B[j % nb])))
            i += 1
        else:
            faces.append(bm.faces.new((A[i % na], B[(j + 1) % nb], B[j % nb])))
            j += 1
    return faces


def copie_faces(faces: list, nom: str):
    """Maillage à part fait de ces faces (mêmes positions, même ordre des faces)."""
    copie = bmesh.new()
    correspondance = {}
    for f in faces:
        sommets = []
        for v in f.verts:
            if v not in correspondance:
                correspondance[v] = copie.verts.new(v.co)
            sommets.append(correspondance[v])
        copie.faces.new(sommets)
    me = bpy.data.meshes.new(nom)
    copie.to_mesh(me)
    copie.free()
    return me


def ajouter_maillage(bm, me) -> tuple:
    """Ajoute les sommets et les faces d'un maillage au bmesh ; renvoie les nouveaux éléments.

    Sans bm.from_mesh : il réutilise la place des sommets supprimés juste avant, si bien que les
    indices (et les sommets tenus en Python) ne désignaient plus les bons sommets.
    """
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    sommets = [bm.verts.new(p) for p in co.reshape(-1, 3)]
    faces = [bm.faces.new([sommets[i] for i in poly.vertices]) for poly in me.polygons]
    for f in faces:
        f.smooth = True
    return sommets, faces


def greffer_une(bm, r: dict, me_main, bord: list) -> tuple:
    """Ajoute la main au maillage et la relie au bord de la manche ; les sens des faces sont accordés.

    Renvoie le journal, et une copie de la main et de la bande (pour la source de la couleur).
    """
    nouveaux, faces_main = ajouter_maillage(bm, me_main)
    aretes_anneau = list({e for v in nouveaux for e in v.link_edges if e.is_boundary})
    anneau = anneau_ordonne(aretes_anneau)
    if len(anneau) != len(aretes_anneau):  # bord de la main pincé ou en plusieurs boucles : bande fausse
        raise ValueError(f"bord de la main irrégulier : {len(anneau)} sommets pour {len(aretes_anneau)} arêtes")
    bande = relier(bm, bord, anneau, r)
    # Sens des faces : la bande suit le corps, puis la main suit la bande
    jeu_bord, jeu_anneau = set(bord), set(anneau)
    cote_manche = next(f for f in bande if any(all(v in jeu_bord for v in e.verts) for e in f.edges))
    arete = next(e for e in cote_manche.edges if all(v in jeu_bord for v in e.verts))
    if not sens_coherent(cote_manche, arete):
        bmesh.ops.reverse_faces(bm, faces=bande)
    cote_main = next(f for f in bande if any(all(v in jeu_anneau for v in e.verts) for e in f.edges))
    arete = next(e for e in cote_main.edges if all(v in jeu_anneau for v in e.verts))
    retournee = not sens_coherent(cote_main, arete)
    if retournee:
        bmesh.ops.reverse_faces(bm, faces=faces_main)
    for e in [e for f in bande for e in f.edges]:
        if all(v in jeu_bord for v in e.verts) or all(v in jeu_anneau for v in e.verts):
            e.smooth = False  # pli net au bord de la manche et au bord de la main
    for f in bande:
        f.smooth = True
    copie = copie_faces(faces_main + bande, f"TMP_main_bande_{r['signe']:+d}")
    info = {"bord": len(bord), "anneau": len(anneau), "bande": len(bande), "main_retournee": retournee}
    return info, copie, len(faces_main)


def uv_du_sommet(obj, i: int) -> tuple:
    me = obj.data
    sommet_du_coin = np.empty(len(me.loops), dtype=np.int64)
    me.loops.foreach_get("vertex_index", sommet_du_coin)
    coin = int(np.flatnonzero(sommet_du_coin == i)[0])
    return tuple(me.uv_layers.active.data[coin].uv)


def uv_du_revers(cuit_corps, positions: np.ndarray, classeur: tuple) -> tuple:
    """UV d'un point du revers de couleur médiane, près du bord : la bande en prend la couleur.

    Lu sur la source encore entière (les indices du classeur sont ceux de ses sommets)."""
    arbre, _, couleurs = classeur
    indices = [arbre.find(p)[1] for p in positions]
    c = couleurs[indices].astype(float)
    k = indices[int(np.argmin(np.linalg.norm(c - np.median(c, axis=0), axis=1)))]
    return uv_du_sommet(cuit_corps, k)


def greffer_mains(g, cuit_corps, reperes_poignets: list, tris_vises: int | None = None) -> dict:
    """Les deux mains : sur le maillage décimé `g`, puis la même main et la même bande sur la source de
    la couleur, avec l'UV d'un point de peau (main) et d'un point du revers (bande)."""
    for o in (g, cuit_corps):
        if not np.allclose(np.array(o.matrix_world), np.eye(4)):
            raise ValueError(f"{o.name} : transformation non appliquée")
    classeur = classeur_peau(cuit_corps)
    reperes = [repere_main(p) for p in reperes_poignets]
    uvs_peau = [uv_de_peau(cuit_corps, r) for r in reperes]
    me_locale, mesures = preparer_main(tris_vises)
    journal = {"main": mesures, "cotes": []}
    copies = []
    bm = bmesh.new()
    bm.from_mesh(g.data)
    for r in reperes:
        retirer_peau(bm, r, classeur)
        bord = bord_de_manche(bm, r)
        positions = np.array([v.co[:] for v in bord])
        uv_bord = uv_du_revers(cuit_corps, positions, classeur)
        me = poser_main(me_locale, r, positions)
        info, copie, n_main = greffer_une(bm, r, me, bord)
        bpy.data.meshes.remove(me)
        copies.append((copie, n_main, uv_bord))
        journal["cotes"].append({"signe": r["signe"], "peau_retiree": r["peau_retiree"],
                                 "boucles_au_bord": r["boucles_au_bord"], "ilots": r.get("ilots_retires", 0),
                                 "pinces": r.get("pinces_reparees", 0)} | info)
    bm.to_mesh(g.data)
    bm.free()
    g.data.update()
    # Source de la couleur : sa peau part aussi, puis la même main et la même bande y sont posées, sans
    # couture (son bord, très fin et irrégulier, n'a pas besoin d'être recousu pour la cuisson)
    bm = bmesh.new()
    bm.from_mesh(cuit_corps.data)
    couche = bm.loops.layers.uv.active
    for r, (copie, n_main, uv_bord), uv_peau in zip(reperes, copies, uvs_peau):
        retirer_peau(bm, r, classeur)
        _, faces = ajouter_maillage(bm, copie)
        for k, f in enumerate(faces):
            uv = uv_peau if k < n_main else uv_bord
            for l in f.loops:
                l[couche].uv = uv
        bpy.data.meshes.remove(copie)
    bm.to_mesh(cuit_corps.data)
    bm.free()
    cuit_corps.data.update()
    bpy.data.meshes.remove(me_locale)
    return journal
