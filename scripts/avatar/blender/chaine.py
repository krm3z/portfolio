"""Phase 02 · chaîne complète d'un avatar, de la source au modèle cuit (exécuté DANS Blender).

Depuis le serveur MCP de Blender :
    exec(open(r"C:/dev/portfolio/scripts/avatar/blender/chaine.py", encoding="utf-8").read())
    chaine_avatar("interieur", 24500, 1024, "avatar", tete_visee=10000, pre_passe=120000)
    chaine_avatar("exterieur", 10500, 512, "avatar-coat", tete_visee=4400, pre_passe=50000, recoupements=True,
                  lisser_visage=True, tris_main=800)

Ordre : greffe de la tête (greffe.py), version B et yeux ouverts, corrections de forme (formes.py),
décimation, vraies mains greffées (mains.py), UV et cuissons (etape-d.py). Ensuite, hors Blender :
scripts/avatar/texture-grise.py. Les mains (1 672 triangles chacune à l'intérieur) s'ajoutent après la
décimation : la cible de la décimation est baissée d'autant pour rester dans les budgets du plan.
Sources attendues dans la scène : SRC_interieur ou SRC_exterieur, et SRC_tete.
"""

exec(open(r"C:/dev/portfolio/scripts/avatar/blender/mains.py", encoding="utf-8").read())

Z_COU = 1.45              # m : tout ce qui est au-dessus compte comme tête (décimation, UV)
Y_AVANT_VISAGE = -0.035   # m : l'île d'UV du visage prend tout ce qui est devant les tempes…
Z_BAS_VISAGE = 1.44       # m : … au-dessus du dessous du menton (et sous le haut du front, calculé d'après les yeux)
DESCENTE_BOUCHE = 0.0045  # m : version B, choisie par Kerem le 15/11/2026


def finesse_texture(obj, cote: int, z_haut_visage: float, yeux: list) -> dict:
    """Taille d'un texel sur le modèle (mm), par zone : contrôle du dépliage."""
    me = obj.data
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    tv = np.empty(n * 3, dtype=np.int32)
    me.loop_triangles.foreach_get("vertices", tv)
    tl = np.empty(n * 3, dtype=np.int32)
    me.loop_triangles.foreach_get("loops", tl)
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    uv = np.empty(len(me.loops) * 2)
    me.uv_layers.active.data.foreach_get("uv", uv)
    p, q = co.reshape(-1, 3)[tv.reshape(-1, 3)], uv.reshape(-1, 2)[tl.reshape(-1, 3)]
    a3 = 0.5 * np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1)
    e1, e2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]
    a2 = 0.5 * np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0])
    mm = 1000 * np.sqrt(np.maximum(a3, 1e-12) / np.maximum(a2 * cote * cote, 1e-9))
    c = p.mean(axis=1)
    visage = (c[:, 1] < -0.035) & (c[:, 2] > 1.44) & (c[:, 2] < z_haut_visage)
    pres_des_yeux = np.min([np.linalg.norm(c - np.array(centre), axis=1) for centre in yeux], axis=0) < 0.018
    zones = {"yeux": pres_des_yeux, "visage": visage, "reste_tete": ~visage & (c[:, 2] > Z_COU), "corps": c[:, 2] <= 1.44}
    return {k: {"mediane_mm": round(float(np.median(mm[m])), 2), "p95_mm": round(float(np.percentile(mm[m], 95)), 2)}
            for k, m in zones.items()}


def corriger_formes(g, cuit_tete, cuit_corps, toit: list) -> dict:
    """Toutes les déformations, dans l'ordre, sur le maillage greffé et sur les sources de la couleur.

    1) version B (bouche descendue) et yeux ouverts, d'après les repères de la tête générée ;
    2) corrections du 15/11 (formes.py), d'après les repères mesurés après l'étape 1.
    """
    rep_a = reperes_tete_finale(cuit_tete)
    for o in (g, cuit_tete):
        descendre_bouche(o, rep_a, DESCENTE_BOUCHE)
        ouvrir_yeux(o, rep_a)
    rep_b = reperes_tete_finale(cuit_tete)
    journal = {}
    for o in (g, cuit_tete):
        modeler_bouche(o, rep_b)
        avancer_nez(o, rep_b)
        journal["visage"] = allonger_visage(o, rep_b, toit)
        arrondir_arriere(o, rep_b)
    # Les mains générées restent jusqu'à la décimation ; les vraies mains les remplacent ensuite (mains.py)
    mains = poignets(cuit_corps)
    journal["poignets"] = [{"signe": p["signe"], "t0": round(p["t0"], 4), "sommets_peau": p["sommets_peau"],
                            "poignet": [round(v, 3) for v in p["poignet"]]} for p in mains]
    return {"rep_a": rep_a, "rep_b": rep_b, "journal": journal, "mains": mains}


def zones_protegees(rep: dict) -> list:
    """Yeux et bouche : ovales gardés à la décimation (centre, demi-largeur, demi-hauteur)."""
    yeux = [(tuple(rep["oeil"][c][:3]), 0.017, 0.0075) for c in ("gauche", "droite")]
    demi = rep.get("demi_bouche") or 0.031
    bouche = ((0.0, rep["bouche"][1], rep["bouche_z"]), demi + 0.006, 0.012)
    return yeux + [bouche]


def corriger_uv_orphelines(obj, nom_cuisson: str, seuil: float = 0.010) -> int:
    """Triangles minuscules dont la texture vient d'ailleurs : leurs UV se posent sur un voisin.

    Un triangle très fin couvre à peine un texel ; à la cuisson, ses texels peuvent revenir à une
    île voisine dans la texture. Sur l'avatar en manteau, un bout de cou se retrouvait ainsi dans les
    cheveux : des éclats blancs. On les repère par la cuisson des positions : le texel au centre des
    UV du triangle est loin de lui sur le modèle (plus de `seuil`). Ses trois UV vont alors au centre
    des UV du voisin le plus proche dont la texture est juste : il prend la couleur de ce voisin.
    """
    pos = np.load(BAKE / f"{nom_cuisson}-position.npy")[::-1]  # lignes remises de bas en haut, comme les UV
    bornes = json.loads((BAKE / f"{nom_cuisson}-position.json").read_text(encoding="utf-8"))
    mini, maxi = np.array(bornes["mini_m"]), np.array(bornes["maxi_m"])
    cote = pos.shape[0]
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.faces.ensure_lookup_table()
    couche = bm.loops.layers.uv.active
    centres_uv = np.array([[sum(l[couche].uv.x for l in f.loops) / len(f.loops),
                            sum(l[couche].uv.y for l in f.loops) / len(f.loops)] for f in bm.faces])
    centres_3d = np.array([tuple(f.calc_center_median()) for f in bm.faces])
    tx = np.clip((centres_uv[:, 0] * cote).astype(int), 0, cote - 1)
    ty = np.clip((centres_uv[:, 1] * cote).astype(int), 0, cote - 1)
    mauvais = np.linalg.norm(mini + pos[ty, tx] * (maxi - mini) - centres_3d, axis=1) > seuil
    n = 0
    for i in np.flatnonzero(mauvais):
        f = bm.faces[int(i)]
        bons = [g.index for v in f.verts for g in v.link_faces if not mauvais[g.index]]
        if not bons:
            continue
        j = min(bons, key=lambda k: float(np.linalg.norm(centres_3d[k] - centres_3d[i])))
        for l in f.loops:
            l[couche].uv = (float(centres_uv[j, 0]), float(centres_uv[j, 1]))
        n += 1
    bm.to_mesh(obj.data)
    bm.free()
    return n


def lisser_normales_visage(obj, rep: dict, iterations: int = 3) -> int:
    """Joues et mâchoire : normales lissées, sommets inchangés (la forme ne bouge pas).

    À 11 000 triangles (avatar en manteau), les grands triangles des joues et de la mâchoire se
    voyaient en facettes. Le Weighted Normal est appliqué (normales personnalisées) ; puis, sur les
    joues et la mâchoire, chaque normale prend la moyenne de ses voisines, plusieurs fois de suite.
    Le nez, les yeux et la bouche sont laissés tels quels : lissés, ils perdraient leur relief à la lumière.
    """
    activer(obj)
    for m in [m for m in obj.modifiers if m.type == "WEIGHTED_NORMAL"]:
        bpy.ops.object.modifier_apply(modifier=m.name)
    me = obj.data
    coins = np.empty(len(me.loops) * 3)
    me.corner_normals.foreach_get("vector", coins)
    coins = coins.reshape(-1, 3)
    normales = np.empty(len(me.vertices) * 3)
    me.vertex_normals.foreach_get("vector", normales)
    normales = normales.reshape(-1, 3)
    co = lire(obj)
    x, y, z = co[:, 0], co[:, 1], co[:, 2]
    z_yeux = z_des_yeux(rep)
    z_bas = rep["dessous_menton"][0]
    poids = (lisse(z_bas - 0.03, z_bas - 0.015, z) * (1 - lisse(z_yeux - 0.02, z_yeux - 0.008, z))
             * (1 - lisse(rep["oreille_y_avant"] - 0.01, rep["oreille_y_avant"] + 0.005, y)))
    nez = (1 - lisse(0.018, 0.028, np.abs(x))) * lisse(rep["bouche_z"], rep["bouche_z"] + 0.01, z)
    demi = rep.get("demi_bouche") or 0.031
    bouche = (1 - lisse(demi + 0.006, demi + 0.016, np.abs(x))) * (1 - lisse(0.010, 0.018, np.abs(z - rep["bouche_z"])))
    poids *= (1 - nez) * (1 - bouche)  # la bouche garde son dessin (pli entre les lèvres)
    aretes = np.empty(len(me.edges) * 2, dtype=np.int64)
    me.edges.foreach_get("vertices", aretes)
    aretes = aretes.reshape(-1, 2)
    for _ in range(iterations):
        somme = normales.copy()
        np.add.at(somme, aretes[:, 0], normales[aretes[:, 1]])
        np.add.at(somme, aretes[:, 1], normales[aretes[:, 0]])
        somme /= np.maximum(np.linalg.norm(somme, axis=1), 1e-9)[:, None]
        normales = normales + poids[:, None] * (somme - normales)
        normales /= np.maximum(np.linalg.norm(normales, axis=1), 1e-9)[:, None]
    sommet_du_coin = np.empty(len(me.loops), dtype=np.int64)
    me.loops.foreach_get("vertex_index", sommet_du_coin)
    w = poids[sommet_du_coin][:, None]
    nouvelles = coins * (1 - w) + normales[sommet_du_coin] * w
    nouvelles /= np.maximum(np.linalg.norm(nouvelles, axis=1), 1e-9)[:, None]
    me.normals_split_custom_set([tuple(n) for n in nouvelles])
    return int((poids > 0.01).sum())


def chaine_avatar(nom: str, cible: int, cote: int, nom_cuisson: str, tete_visee: int, pre_passe: int,
                  recoupements: bool = False, portee: float = 0.02, extrusion: float = 0.008,
                  lisser_visage: bool = False, tris_main: int | None = None) -> dict:
    """De la source au modèle cuit : greffe, déformations, décimation, mains, UV, cuissons.

    nom : « interieur » ou « exterieur ». Les déformations sont appliquées avant la décimation, au
    maillage greffé et aux sources qui donnent la couleur : la texture est cuite sur la forme finale.
    tris_main : triangles visés par main (None : la main du pack telle quelle, 1 672 triangles).
    """
    for o in [o for o in bpy.data.objects if o.name in (f"GREFFE_{nom}", f"CUIT_corps_{nom}", f"CUIT_tete_{nom}",
                                                      f"AVATAR_{nom}", f"AVATAR_{nom}_B") or o.name.startswith("TMP_")]:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    r = greffer(bpy.data.objects[f"SRC_{nom}"], bpy.data.objects["SRC_tete"], nom,
                tris_corps=220000 if not recoupements else 200000, tris_tete=120000, recoupements=recoupements)
    g, info = r["objet"], r["info"]
    toit = toit_final(info)
    union = nettoyer_union(g)
    lisser_jonction(g, r["cuit_corps"], toit, iterations=20)
    formes = corriger_formes(g, r["cuit_tete"], r["cuit_corps"], toit)
    rep = reperes_tete_finale(r["cuit_tete"])    # repères de la forme finale
    yeux = [rep["oeil"][c][:3] for c in ("gauche", "droite")]
    dec = decimer_greffe(g, Z_COU, cible, tete_visee, zones_protegees(rep), pre_passe)
    lisser_jonction(g, r["cuit_corps"], toit, iterations=3)  # facettes laissées par la décimation au cou
    mains = greffer_mains(g, r["cuit_corps"], formes["mains"], tris_main)  # Kerem, 26/11/2026
    g.name = f"AVATAR_{nom}"
    ranger(g, "AVATAR")
    g["reperes"] = json.dumps(rep)
    while g.data.uv_layers:
        g.data.uv_layers.remove(g.data.uv_layers[0])
    g.data.uv_layers.new(name="UVMap")
    z_yeux = (yeux[0][2] + yeux[1][2]) / 2
    z_haut_visage = z_yeux + 0.060  # au-dessus : la mèche et les cheveux, dépliés à part
    uv = uv_visage_continu(g, Z_COU, Z_BAS_VISAGE + 0.005, y_avant=Y_AVANT_VISAGE, facteur_tete=3.0, facteur_visage=1.5,
                           marge=2 / cote, z_haut=z_haut_visage, yeux=yeux)
    for o in bpy.data.objects:
        if o.type == "MESH" and o is not g:
            o.hide_render = True
    bake_couleur([r["cuit_corps"], r["cuit_tete"]], g, cote, nom_cuisson, extrusion=extrusion, portee=portee)
    _, bornes = bake_position(g, cote, nom_cuisson)
    for o in (r["cuit_corps"], r["cuit_tete"]):
        o.hide_render = True
        o.hide_set(True)
    bake_ao(g, cote, nom_cuisson)
    (BAKE / f"{nom_cuisson}-position.json").write_text(json.dumps({
        "mini_m": bornes[0], "maxi_m": bornes[1], "toit": [[y, z] for y, z in toit], "reperes": rep,
        "visage": [Y_AVANT_VISAGE, Z_BAS_VISAGE, z_haut_visage]}, indent=2),  # bornes de l'île d'UV du visage
        encoding="utf-8")
    uv_corrigees = corriger_uv_orphelines(g, nom_cuisson)
    if lisser_visage:
        lisser_normales_visage(g, rep)
    topo = topologie(g)
    garde = ("triangles", "aretes_de_bord", "aretes_non_manifold", "morceaux")
    return {"union": {k: union[k] for k in garde}, "decimation": dec, "topologie": {k: topo[k] for k in garde},
            "mains": mains, "uv": uv, "uv_corrigees": uv_corrigees, "finesse": finesse_texture(g, cote, z_haut_visage, yeux), "formes": formes["journal"],
            "bouche": {"avant": formes["rep_b"]["demi_bouche"], "apres": rep["demi_bouche"]},
            "nez": {"avant": formes["rep_b"]["bout_nez"], "apres": rep["bout_nez"]},
            "menton": {"avant": formes["rep_b"]["dessous_menton"], "apres": rep["dessous_menton"]}}
