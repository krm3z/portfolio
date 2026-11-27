"""Phase 02 · étape F : rigs Mixamo, actions, accessoires (exécuté DANS Blender).

Depuis le serveur MCP de Blender, dans une session vide :
    exec(open(r"C:/dev/portfolio/scripts/avatar/blender/etape-f.py", encoding="utf-8").read())
    preparer_session()           # modèles finaux ajoutés depuis greffe-en-cours.blend
    rig = monter_rig("interieur") # armature Mixamo, poids copiés sur notre maillage, actions nommées

Kerem, 27/11/2026 (prompts/02-etape-f.md) : auto-rig Mixamo en « Standard Skeleton (65) », avec doigts,
sur les OBJ nus. Mixamo renvoie notre maillage tel quel (A-pose, mêmes sommets dans le même ordre) avec
52 os (les bouts de doigts sont ignorés à l'import). Données en mètres, mais armature à l'échelle 0,01 :
on la remet à 1, sans toucher aux courbes (la position des hanches est déjà en mètres).

On garde NOS maillages (UV, normales lissées, matières grises) et on y copie les poids de Mixamo, sommet
par sommet, après avoir vérifié que les positions coïncident. Les os perdent leur préfixe
« mixamorig: » (three.js retire les « : ») : mêmes noms dans les deux avatars.
"""

import json
import re
from pathlib import Path

import bmesh
import bpy
import numpy as np
import math

from mathutils import Matrix, Quaternion, Vector, kdtree

RACINE = Path(r"C:/dev/portfolio")
MIXAMO = RACINE / "blender" / "mixamo"
SOURCE = RACINE / "blender" / "source" / "greffe-en-cours.blend"
OFFSETS = RACINE / "blender" / "avatar-offsets.json"
PREFIXE = re.compile(r"^mixamorig\d*:")
OBJETS_SOURCE = ("AVATAR_interieur", "AVATAR_exterieur", "LUNETTES", "LUNETTES_500", "MONTRE", "MANTEAU_cintre")
# Clips de chaque avatar : nom de l'action → fichier déposé par Kerem dans blender/mixamo/
CLIPS = {
    "interieur": {"idle": "interieur-idle.fbx", "wave": "interieur-wave.fbx", "standToSit": "interieur-standToSit.fbx",
                  "sitIdle": "interieur-sitIdle.fbx", "typing": "interieur-typing.fbx",
                  "sitToType": "interieur-sitToType.fbx", "typeToSit": "interieur-typeToSit.fbx",
                  "walk": "interieur-walking.fbx"},
    "exterieur": {"walk": "exterieur-walk.fbx", "idle": "exterieur-idle.fbx"},
}
ECART_MAX_SOMMETS = 0.001  # m : au-delà, les sommets de Mixamo ne sont plus les nôtres


# ---------- session ----------

def preparer_session() -> dict:
    """Session vide, puis les modèles finaux (avatars, lunettes, montre, manteau) ajoutés depuis la scène de travail.

    Vide toute la scène : refusé si un fichier est ouvert (avatar.blend ou autre), pour ne rien détruire."""
    if bpy.data.filepath:
        raise RuntimeError(f"session non vide ({bpy.data.filepath}) : ouvrir une nouvelle session de Blender d'abord")
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    with bpy.data.libraries.load(str(SOURCE), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n in OBJETS_SOURCE]
    for lib in list(bpy.data.libraries):
        bpy.data.libraries.remove(lib)
    rangement = {"AVATAR_interieur": "INTERIEUR", "LUNETTES": "INTERIEUR", "MONTRE": "INTERIEUR",
                 "AVATAR_exterieur": "EXTERIEUR", "LUNETTES_500": "EXTERIEUR", "MANTEAU_cintre": "MANTEAU"}
    for o in dst.objects:
        nom = rangement[o.name]
        col = bpy.data.collections.get(nom) or bpy.data.collections.new(nom)
        if col.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(col)
        col.objects.link(o)
    sc = bpy.context.scene
    sc.render.fps = 30
    sc.unit_settings.system = "METRIC"
    return {o.name: len(o.data.polygons) for o in dst.objects if o.type == "MESH"}


def importer_fbx(chemin: Path) -> list:
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(chemin), ignore_leaf_bones=True, automatic_bone_orientation=False)
    return [o for o in bpy.data.objects if o not in avant]


def sans_prefixe(nom: str) -> str:
    return PREFIXE.sub("", nom)


def courbes(action) -> list:
    """Courbes d'une action de Blender 5 (calques, bandes, sacs de canaux)."""
    return [fc for calque in action.layers for bande in calque.strips for sac in bande.channelbags for fc in sac.fcurves]


def sac_de_canaux(action):
    return action.layers[0].strips[0].channelbags[0]


# ---------- rig ----------

def appliquer_echelle(arm) -> None:
    """Armature remise à l'échelle 1 (données déjà en mètres), rotation appliquée : repère identité."""
    arm.scale = (1.0, 1.0, 1.0)
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)


def renommer_os(arm) -> int:
    n = 0
    for b in arm.data.bones:
        nouveau = sans_prefixe(b.name)
        if nouveau != b.name:
            b.name = nouveau
            n += 1
    return n


def copier_poids(maillage_mixamo, notre) -> dict:
    """Poids de Mixamo copiés sur notre maillage, sommet par sommet (positions vérifiées d'abord)."""
    m_mix, m_notre = np.array(maillage_mixamo.matrix_world), np.array(notre.matrix_world)
    co_mix = np.array([v.co[:] for v in maillage_mixamo.data.vertices]) @ m_mix[:3, :3].T + m_mix[:3, 3]
    co_notre = np.array([v.co[:] for v in notre.data.vertices]) @ m_notre[:3, :3].T + m_notre[:3, 3]
    if co_mix.shape != co_notre.shape:
        raise ValueError(f"nombre de sommets différent : {len(co_mix)} contre {len(co_notre)}")
    ecart = float(np.abs(co_mix - co_notre).max())
    if ecart > ECART_MAX_SOMMETS:
        raise ValueError(f"sommets décalés de {ecart * 1000:.1f} mm : l'ordre n'est plus le même")
    for g in list(notre.vertex_groups):
        notre.vertex_groups.remove(g)
    noms = {g.index: sans_prefixe(g.name) for g in maillage_mixamo.vertex_groups}
    groupes = {i: notre.vertex_groups.new(name=n) for i, n in noms.items()}
    sans_poids = 0
    for v in maillage_mixamo.data.vertices:
        if not v.groups:
            sans_poids += 1
        for g in v.groups:
            groupes[g.group].add([v.index], g.weight, "REPLACE")
    return {"ecart_max_mm": round(ecart * 1000, 3), "groupes": len(groupes), "sommets_sans_poids": sans_poids}


def lier_au_rig(obj, arm) -> None:
    """Notre maillage suit l'armature : parent sans décalage, modificateur Armature en premier."""
    monde = obj.matrix_world.copy()
    obj.parent = arm
    obj.matrix_parent_inverse = arm.matrix_world.inverted()
    obj.matrix_world = monde
    for m in [m for m in obj.modifiers if m.type == "ARMATURE"]:
        obj.modifiers.remove(m)
    mod = obj.modifiers.new("ARMATURE", "ARMATURE")
    mod.object = arm
    obj.modifiers.move(len(obj.modifiers) - 1, 0)  # en premier, sans opérateur (pas de boucle sur un contexte refusé)


def nettoyer_action(action) -> dict:
    """Préfixes retirés des chemins ; échelles toutes à 1 et positions constantes des os retirées.

    Mixamo écrit une échelle et une position pour chaque os. Seules les hanches se déplacent : les
    autres positions et toutes les échelles sont des constantes (vérifié avant de les retirer).
    """
    sac = sac_de_canaux(action)
    echelle_max, retirees, positions_gardees = 0.0, 0, []
    for fc in list(sac.fcurves):
        fc.data_path = sans_prefixe_chemin(fc.data_path)
        valeurs = np.array([k.co[1] for k in fc.keyframe_points])
        if fc.data_path.endswith(".scale"):
            echelle_max = max(echelle_max, float(np.abs(valeurs - 1.0).max()))
            if np.abs(valeurs - 1.0).max() < 1e-4:
                sac.fcurves.remove(fc)
                retirees += 1
        elif fc.data_path.endswith(".location") and '"Hips"' not in fc.data_path:
            if np.abs(valeurs).max() < 2e-4:  # moins de 0,2 mm : l'os ne bouge pas de sa place
                sac.fcurves.remove(fc)
                retirees += 1
            else:
                positions_gardees.append((fc.data_path, round(float(np.abs(valeurs).max()) * 1000, 2)))
    for groupe in sac.groups:
        groupe.name = sans_prefixe(groupe.name)
    return {"ecart_echelle_max": round(echelle_max, 6), "courbes_retirees": retirees, "courbes": len(sac.fcurves),
            "positions_gardees_mm": positions_gardees[:6]}


def sans_prefixe_chemin(chemin: str) -> str:
    return re.sub(r'pose\.bones\["mixamorig\d*:', 'pose.bones["', chemin)


def importer_action(arm, chemin: Path, nom: str) -> dict:
    """Une animation Mixamo devient l'action `nom` de notre armature, par transfert de pose.

    Les fichiers d'animation de Mixamo ont une armature au repos en T-pose (bras horizontaux) ; la
    nôtre est au repos en A-pose, la pose du maillage (bras 55° plus bas). Recopier les rotations
    telles quelles abaissait les bras de 55° : coudes dans le torse, mains croisées. Chaque os de
    notre armature recopie donc la pose de l'os de l'animation dans le repère du monde (contrainte
    Copy Transforms), puis tout est cuit image par image dans une nouvelle action.
    """
    nouveaux = importer_fbx(chemin)
    source = next(o for o in nouveaux if o.type == "ARMATURE")
    action_source = source.animation_data.action
    source.scale = (1.0, 1.0, 1.0)  # données en mètres, comme notre armature
    debut, fin = (int(x) for x in action_source.frame_range)
    ancienne = bpy.data.actions.get(nom)
    if ancienne:
        bpy.data.actions.remove(ancienne)
    for pb in arm.pose.bones:
        c = pb.constraints.new("COPY_TRANSFORMS")
        c.name = "TRANSFERT"
        c.target = source
        c.subtarget = next(b.name for b in source.data.bones if sans_prefixe(b.name) == pb.name)
    arm.animation_data.action = None
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    bpy.ops.pose.select_all(action="SELECT")
    bpy.ops.nla.bake(frame_start=debut, frame_end=fin, step=1, only_selected=True, visual_keying=True,
                     clear_constraints=True, use_current_action=False, bake_types={"POSE"})
    bpy.ops.object.mode_set(mode="OBJECT")
    action = arm.animation_data.action
    arm.animation_data.action = None
    action.name = nom
    action.use_fake_user = True
    for o in nouveaux:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.actions.remove(action_source)
    info = nettoyer_action(action)
    info |= {"images": fin - debut + 1, "duree_s": round((fin - debut) / 30, 2)}
    return info


def refaire_actions(cle: str) -> dict:
    """Toutes les actions d'un avatar refaites par transfert de pose, pistes NLA reconstruites."""
    arm = bpy.data.objects[f"RIG_{cle}"]
    pose_de_repos(arm)
    actions = {clip: importer_action(arm, MIXAMO / fichier, nom_action(cle, clip)) for clip, fichier in CLIPS[cle].items()}
    pistes_nla(arm, {clip: bpy.data.actions[nom_action(cle, clip)] for clip in CLIPS[cle]})
    pose_de_repos(arm)
    return actions


def monter_rig(cle: str) -> dict:
    """Armature d'un avatar : import du personnage riggé, échelle, os renommés, poids, actions."""
    nouveaux = importer_fbx(MIXAMO / f"{cle}-perso.fbx")
    arm = next(o for o in nouveaux if o.type == "ARMATURE")
    maillage = next(o for o in nouveaux if o.type == "MESH")
    if arm.animation_data and arm.animation_data.action:  # pose de T de Mixamo : inutile
        bpy.data.actions.remove(arm.animation_data.action)
    appliquer_echelle(arm)
    arm.name = arm.data.name = f"RIG_{cle}"
    renommes = renommer_os(arm)
    notre = bpy.data.objects[f"AVATAR_{cle}"]
    poids = copier_poids(maillage, notre)
    bpy.data.objects.remove(maillage, do_unlink=True)
    for col in list(arm.users_collection):
        col.objects.unlink(arm)
    bpy.data.collections[cle.upper()].objects.link(arm)
    lier_au_rig(notre, arm)
    arm.animation_data_create()
    actions = {clip: importer_action(arm, MIXAMO / fichier, nom_action(cle, clip)) for clip, fichier in CLIPS[cle].items()}
    pistes_nla(arm, {clip: bpy.data.actions[nom_action(cle, clip)] for clip in CLIPS[cle]})
    return {"os": len(arm.data.bones), "os_renommes": renommes, "poids": poids, "actions": actions}


def nom_action(cle: str, clip: str) -> str:
    """Les actions vivent toutes dans le même fichier : celles de l'extérieur portent son nom.

    Le nom du clip dans le .glb vient de la piste NLA (walk, idle…), pas de l'action."""
    return clip if cle == "interieur" else f"{cle}_{clip}"


def pistes_nla(arm, actions: dict) -> None:
    """Une piste NLA par clip, nommée comme le clip, toutes coupées : l'export les sort une par une.

    Mode d'export « NLA_TRACKS » : avec « ACTIONS », chaque .glb aurait reçu les actions des deux
    avatars (mêmes noms d'os)."""
    ad = arm.animation_data
    for piste in list(ad.nla_tracks):
        ad.nla_tracks.remove(piste)
    ad.action = None
    for clip, action in actions.items():
        piste = ad.nla_tracks.new()
        piste.name = clip
        bande = piste.strips.new(clip, int(action.frame_range[0]), action)
        bande.name = clip
        piste.mute = True


# ---------- accessoires ----------

def attacher_a_l_os(obj, arm, os_nom: str) -> None:
    """Enfant rigide d'un os (les lunettes suivent la tête), position du monde gardée."""
    monde = obj.matrix_world.copy()
    obj.parent = arm
    obj.parent_type = "BONE"
    obj.parent_bone = os_nom
    bpy.context.view_layer.update()
    obj.matrix_world = monde


def pose_de_repos(arm) -> None:
    """Tous les os à leur position de repos (sans action, ils gardent la dernière pose évaluée)."""
    if arm.animation_data:
        arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
        pb.rotation_euler = (0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)
    bpy.context.view_layer.update()


def poids_depuis_la_peau(obj, peau, arm, voisins: int = 4, os_permis: tuple = ("LeftForeArm", "LeftHand")) -> dict:
    """Poids de la montre pris sur la peau du poignet (4 sommets les plus proches, selon l'inverse de la
    distance), puis modificateur Armature : elle tourne avec le poignet au lieu de flotter. Seuls
    l'avant-bras et la main comptent : le pouce aurait tordu le bracelet."""
    co_peau = np.array([v.co[:] for v in peau.data.vertices])
    arbre = kdtree.KDTree(len(co_peau))
    for i, p in enumerate(co_peau):
        arbre.insert(p, i)
    arbre.balance()
    noms = {g.index: g.name for g in peau.vertex_groups}
    for g in list(obj.vertex_groups):
        obj.vertex_groups.remove(g)
    groupes = {}
    m = obj.matrix_world
    distance_max = 0.0
    for v in obj.data.vertices:
        proches = arbre.find_n(m @ v.co, voisins)
        distance_max = max(distance_max, proches[0][2])
        poids = {}
        for _, i, d in proches:
            w_d = 1.0 / max(d, 1e-4)
            for g in peau.data.vertices[i].groups:
                if noms[g.group] in os_permis:
                    poids[g.group] = poids.get(g.group, 0.0) + g.weight * w_d
        total = sum(poids.values())
        if total <= 0:
            raise ValueError(f"sommet {v.index} de {obj.name} sans poids sur {os_permis}")
        for k, w in poids.items():
            if w / total < 0.01:
                continue
            if k not in groupes:
                groupes[k] = obj.vertex_groups.new(name=noms[k])
            groupes[k].add([v.index], w / total, "REPLACE")
    monde = obj.matrix_world.copy()
    obj.parent = arm
    obj.parent_type = "OBJECT"
    obj.matrix_parent_inverse = arm.matrix_world.inverted()
    obj.matrix_world = monde
    mod = obj.modifiers.get("ARMATURE") or obj.modifiers.new("ARMATURE", "ARMATURE")
    mod.object = arm
    return {"groupes": sorted(g.name for g in groupes.values()), "distance_max_mm": round(distance_max * 1000, 1)}


def attacher_accessoires() -> dict:
    """À faire en pose de repos : lunettes et montre ont été posées sur l'avatar en A-pose."""
    ri, re_ = bpy.data.objects["RIG_interieur"], bpy.data.objects["RIG_exterieur"]
    for arm in (ri, re_):
        pose_de_repos(arm)
    attacher_a_l_os(bpy.data.objects["LUNETTES"], ri, "Head")
    attacher_a_l_os(bpy.data.objects["LUNETTES_500"], re_, "Head")
    return {"montre": poids_depuis_la_peau(bpy.data.objects["MONTRE"], bpy.data.objects["AVATAR_interieur"], ri)}


def marche_sur_place(action) -> dict:
    """Avance des hanches retirée : la marche reste sur place, la boucle se referme.

    Mixamo a rendu Walking avec son avance (les hanches avancent de 1,55 m par cycle). Le site déplace
    lui-même l'avatar (phase 05) : on retire de chaque composante de la position des hanches la droite
    qui va de la première à la dernière image. Le balancement et le rebond restent."""
    sac = sac_de_canaux(action)
    debut, fin = action.frame_range
    avance = []
    for fc in sac.fcurves:
        if fc.data_path == 'pose.bones["Hips"].location':
            v0, v1 = fc.evaluate(debut), fc.evaluate(fin)
            for k in fc.keyframe_points:
                part = (k.co[0] - debut) / (fin - debut)
                decalage = part * (v1 - v0)
                k.co[1] -= decalage
                k.handle_left[1] -= decalage
                k.handle_right[1] -= decalage
            fc.update()
            avance.append(v1 - v0)
    distance = float(np.linalg.norm(avance))
    return {"avance_m": round(distance, 4), "vitesse_m_s": round(distance / ((fin - debut) / 30), 3)}


def ouvrir_les_bras(action, arm, angle_deg: float, os_bras: tuple = ("LeftArm", "RightArm")) -> int:
    """Équivalent du réglage « Character Arm-Space » de Mixamo : chaque bras s'écarte du corps.

    Une rotation constante autour de l'axe avant du personnage (monde Y), exprimée dans le repère de
    repos de l'os, s'applique après celle de l'animation : tout le bras pivote à l'épaule, vers
    l'extérieur, sans changer le geste. La chemise ample élargit le torse : sans cela, coudes et
    avant-bras entraient dans le corps dans idle, walk et wave."""
    if action.get("ouverture_bras_deg"):  # un second appel doublerait l'angle
        raise ValueError(f"{action.name} : bras déjà écartés de {action['ouverture_bras_deg']}°")
    action["ouverture_bras_deg"] = angle_deg
    sac = sac_de_canaux(action)
    n = 0
    for nom in os_bras:
        os_ = arm.data.bones[nom]
        signe = -1.0 if nom.startswith("Left") else 1.0  # autour de -Y, le bras gauche (+X) monte vers l'extérieur
        axe_local = os_.matrix_local.to_3x3().inverted() @ Vector((0.0, signe, 0.0))
        r = Quaternion(axe_local.normalized(), math.radians(angle_deg))
        chemin = f'pose.bones["{nom}"].rotation_quaternion'
        fc = [sac.fcurves.find(chemin, index=i) for i in range(4)]
        if any(c is None for c in fc):
            raise ValueError(f"{action.name} : pas de rotation pour {nom}")
        for k in range(len(fc[0].keyframe_points)):
            q = Quaternion([c.keyframe_points[k].co[1] for c in fc])
            q2 = r @ q
            for i, c in enumerate(fc):
                kp = c.keyframe_points[k]
                d = q2[i] - kp.co[1]
                kp.co[1] = q2[i]
                kp.handle_left[1] += d
                kp.handle_right[1] += d
        for c in fc:
            c.update()
        n += 1
    return n


BRAS_DROIT = ("RightShoulder", "RightArm", "RightForeArm", "RightHand")


def creer_wave_seated() -> dict:
    """F4 : waveSeated, le bras droit de wave seul (épaule, bras, avant-bras, main, doigts).

    Joué par-dessus sitIdle : le reste du corps garde la pose assise. Dans le site, sitIdle est
    découpé en deux clips synchrones (corps sans bras droit, bras droit seul) et seul le bras passe
    en fondu vers waveSeated (plan, section 4)."""
    source = bpy.data.actions["wave"]
    ancienne = bpy.data.actions.get("waveSeated")
    if ancienne:
        bpy.data.actions.remove(ancienne)
    action = source.copy()
    action.name = "waveSeated"
    action.use_fake_user = True
    sac = sac_de_canaux(action)
    gardees = 0
    for fc in list(sac.fcurves):
        os_ = fc.data_path.split('"')[1] if '"' in fc.data_path else ""
        if os_.startswith(BRAS_DROIT):
            gardees += 1
        else:
            sac.fcurves.remove(fc)
    return {"courbes": gardees, "os": sorted({fc.data_path.split('"')[1] for fc in sac.fcurves})}
