"""Phase 02 · F8 : rendu du poster de l'avatar (exécuté DANS Blender, sur avatar.blend).

Depuis le serveur MCP de Blender :
    exec(open(r"C:/dev/portfolio/scripts/avatar/blender/poster.py", encoding="utf-8").read())
    rendre_poster()
puis, hors Blender : .venv/Scripts/python scripts/avatar/poster.py (fond --night, WebP, part d'ambre).

Kerem assis (sitIdle), en buste, de trois quarts, liseré ambre derrière à gauche. Film transparent :
AgX décalerait la couleur d'un fond rendu dans Blender ; le fond #0E0F11 est posé ensuite (plan, section 4).
"""

exec(open(r"C:/dev/portfolio/scripts/avatar/blender/rendus.py", encoding="utf-8").read())
exec(open(r"C:/dev/portfolio/scripts/avatar/blender/etape-f.py", encoding="utf-8").read())

POSE = ("sitIdle", 60)   # clip et image : assis, mains sur les genoux
AZIMUT = 35              # degrés : trois quarts, l'avatar tourné vers la gauche de l'image
CADRE = (0.10, -0.02, 1.06)  # point visé (m) : haut de la poitrine, l'avatar assis à l'origine
DISTANCE = 2.7
LISERE_W = 6000              # W : liseré derrière l'avatar, côté gauche de l'image (1 800 W : invisible)


def placer_lisere() -> None:
    """Liseré ambre derrière l'avatar par rapport à la caméra, côté gauche de l'image : il dessine le bord
    de l'épaule et des cheveux (dans le studio de rendus.py, il éclairait une face cachée)."""
    import math
    from mathutils import Vector
    a = math.radians(AZIMUT)
    devant = Vector((-math.sin(a), math.cos(a), 0.0))      # de la caméra vers l'avatar
    gauche = Vector((-math.cos(a), -math.sin(a), 0.0))     # gauche de l'image
    cible = Vector((0.0, 0.0, 1.15))
    lum = bpy.data.objects["LISERE_AMBRE"]
    lum.location = cible + devant * 1.3 + gauche * 0.55 + Vector((0.0, 0.0, 0.30))
    regarder(lum, cible)
    lum.data.energy = LISERE_W


def rendre_poster() -> str:
    arm = bpy.data.objects["RIG_interieur"]
    arm.animation_data.action = bpy.data.actions[POSE[0]]
    bpy.context.scene.frame_set(POSE[1])
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = o.name not in ("AVATAR_interieur", "LUNETTES", "MONTRE")
    studio(AZIMUT, cible=CADRE, lisere=True)
    placer_lisere()
    camera(AZIMUT, CADRE, DISTANCE, focale=70)
    chemin = rendre(BRUT.parent / "etape-f" / "poster-transparent.png", 1600, 1000, transparent=True)
    pose_de_repos(arm)
    return str(chemin)
