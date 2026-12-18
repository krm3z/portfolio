"""Chemin de l'avatar : courbe lissée, rééchantillonnage à pas constant, profil en hauteur (pente bornée).

Module pur (sans bpy) : le même calcul que dev/lib/chemin.mjs pour la polyligne ; un test croisé compare les deux.
"""

import math

VITESSE_MARCHE = 1.223  # m/s, blender/avatar-offsets.json → marche.vitesse_m_s


def distance(a: list[float], b: list[float]) -> float:
    return math.dist(a, b)


def longueur(points: list[list[float]]) -> float:
    return sum(distance(points[i - 1], points[i]) for i in range(1, len(points)))


def point_a(points: list[list[float]], d: float) -> list[float]:
    """Position à la distance d depuis le début (bornée aux extrémités)."""
    if d <= 0:
        return list(points[0])
    parcouru = 0.0
    for i in range(1, len(points)):
        segment = distance(points[i - 1], points[i])
        if parcouru + segment >= d and segment > 0:
            u = (d - parcouru) / segment
            return [a + (b - a) * u for a, b in zip(points[i - 1], points[i])]
        parcouru += segment
    return list(points[-1])


def reechantillonner(points: list[list[float]], pas: float) -> list[list[float]]:
    """Points espacés d'un pas constant ; le pas est ajusté pour tomber juste sur le dernier point."""
    total = longueur(points)
    n = max(1, round(total / pas))
    return [list(points[-1]) if k == n else point_a(points, total * k / n) for k in range(n + 1)]


def catmull_rom(points: list[list[float]], par_segment: int = 24) -> list[list[float]]:
    """Courbe de Catmull-Rom (centripète) passant par les points de contrôle : un virage doux, sans coin."""
    p = [points[0]] + [list(q) for q in points] + [points[-1]]
    sortie = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        t0 = 0.0
        t1 = t0 + max(distance(p0, p1), 1e-6) ** 0.5
        t2 = t1 + max(distance(p1, p2), 1e-6) ** 0.5
        t3 = t2 + max(distance(p2, p3), 1e-6) ** 0.5
        for k in range(par_segment):
            t = t1 + (t2 - t1) * k / par_segment

            def lerp(a, b, ta, tb):
                return [x + (y - x) * (t - ta) / (tb - ta) for x, y in zip(a, b)]

            a1, a2, a3 = lerp(p0, p1, t0, t1), lerp(p1, p2, t1, t2), lerp(p2, p3, t2, t3)
            b1, b2 = lerp(a1, a2, t0, t2), lerp(a2, a3, t1, t3)
            sortie.append(lerp(b1, b2, t1, t2))
    sortie.append(list(points[-1]))
    return sortie


def profil(hauteurs: list[float], pas: float, pente_max: float, fenetre: float = 2.0) -> list[float]:
    """Hauteurs lissées (moyenne glissante) puis pente bornée, sans changer la dernière hauteur (le pied de la marche)."""
    n = len(hauteurs)
    demi = max(1, round(fenetre / pas / 2))
    lisse = [sum(hauteurs[max(0, i - demi):min(n, i + demi + 1)]) / (min(n, i + demi + 1) - max(0, i - demi)) for i in range(n)]
    lisse[-1] = hauteurs[-1]
    ecart = pente_max * pas
    for i in range(n - 2, -1, -1):  # depuis l'arrivée : on ne monte ni ne descend plus vite que la pente maximale
        lisse[i] = min(max(lisse[i], lisse[i + 1] - ecart), lisse[i + 1] + ecart)
    return lisse


def duree_marche(metres: float, vitesse: float = VITESSE_MARCHE) -> float:
    return metres / vitesse
