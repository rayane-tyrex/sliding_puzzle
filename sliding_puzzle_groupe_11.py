#  =========================== Importation des modules  ====================================

import heapq
import time
from collections import deque
import threading
import sys
import random
import csv

# les sous fonctions permettant de gérer plus facilement les fonctions principales 

def afficher_timer(debut:float, stop_event:threading.Event):
    """
    Affiche en temps réel le temps écoulé depuis le lancement
    de l'algorithme.

    Cette fonction est exécutée dans un thread séparé et
    s'arrête lorsque l'événement ``stop_event`` est déclenché.

    Args:
        debut (float):
            Valeur retournée par ``time.perf_counter()`` au début
            de l'exécution.

        stop_event (threading.Event):
            Événement utilisé pour arrêter l'affichage du timer.
    
    """
    # Tant que le thread principal n'a pas demandé l'arrêt
    while not stop_event.is_set():
        
        # Calcul le temps écoulé depuis le début de l'algorithme 
        temps = time.perf_counter() - debut
        # Réécrit la même ligne dans le terminal (\r ramène le curseur
        # au début de la ligne au lieu d'en créer une nouvelle)
        sys.stdout.write(f"\r⏱ Temps écoulé : {temps:.2f} s")
        # Force l'affichage immédiat dans le terminal  
        sys.stdout.flush()

        # attend 0,5 seconde avant la prochaine mise à jour
        time.sleep(0.5)



def nombre_inversion(liste):
    """
    Calcule le nombre d'inversion de paires
    
    Args:
        liste (liste) liste de la grille applatit sans 0

    Retourne:
        int: nombre d'inversion
    """
    
    # Initialise le compteur d'inversion
    nbr_inv = 0
    # Parcours chaque élément de la liste
    for i in range(len(liste)):

        # Compare l'élément courant avec tous les éléments suivants
        for j in range(i+1, len(liste)):

            # Si les deux éléments sont dans le mauvais ordre
            # une inversion est trouvée
            if liste[i] > liste[j]:
                nbr_inv+=1

    return nbr_inv

def echanger(etat:tuple([int]), i:int, j:int):
    """
    permet de changer deux tuiles

    Args:
        etat(tuple([int])): etat du taquin
        i,j: int les positions des tuiles a echanger
    
    Retourne:
        tuple: etat du taquin après inversion
    """
    copie = list(etat)
    copie[i], copie[j] = copie[j], copie[i]

    return tuple(copie)

def positions_voisines(p:int,n:int):
    """
    Trouve les voisins de la tuile 0
    Args:
        p(int): position du 0
        n(int): la taille du taquin

    Retourne:
        list([int]): liste des positons voisins à 0

    """

    # liste des positions voisines de la case vide
    voisins = []

    # Determine la ligne et la colonne de la case vide
    ligne,colonne = divmod(p,n)

    # Deplacement vers le haut
    if ligne > 0:
        voisins.append(p - n)

    # Deplacement vers le bas
    if ligne < n-1:
        voisins.append(p + n)

    # Deplacement vers la gauche
    if colonne > 0:
        voisins.append(p - 1)

    # Deplacement vers la droite
    if colonne < n-1:
        voisins.append(p + 1)
    
    return voisins

def voisins(etat: tuple[int], n:int):
    """
    Génère tous les voisins d'un état.

    Args:
        etat (tuple[int]): État courant.
        n (int): Taille de la grille.

    Yields:
        tuple[int]: Un état voisin obtenu après un déplacement légal.
    """

    # Recherche la position de la case vide
    pos0 = etat.index(0)
    
    # Récupère toutes les positions voisins de la case vide
    voisins = positions_voisines(pos0,n)
    for pos in voisins:
        copie = list(etat)  # on fait une copie de l'état courant

        # Echange la case vide avec la case voisine
        copie[pos0], copie[pos] = copie[pos], copie[pos0]

        # Retourne le nouvel état
        yield tuple(copie)



def BFS(etat_initial_list: list):
    """
    Résout un taquin 3x3 en utilisant l'algorithme
    Breadth-First Search (BFS).

    Args:
        etat_initial_list (list[int]):
            État initial du taquin sous forme de liste aplatie.

    Returns:
        list[tuple[int]] | None:
            La liste des états menant à la solution,
            ou None si aucune solution n'est trouvée.
    """

    # Calcule la taille du taquin (ici n = 3)
    n = int(len(etat_initial_list) ** 0.5)

    #  Compteur pour le nombre de noeuds explorés
    global NOEUDS

    # Convertit l'état initial en tuple afin qu'il puisse être
    # utilisé comme clé dans un ensemble ou un dictionnaire
    etat_initial_tuple = tuple(etat_initial_list)

    # Ensemble des états déjà visités
    visites = {etat_initial_tuple}

    # File FIFO utilisée par le parcours en largeur
    file_attentes = deque()
    file_attentes.append(etat_initial_tuple)

    # Construction de l'état objectif
    objectif = tuple(range(1, n * n)) + (0,)

    # Associe à chaque état son parent afin de reconstruire
    # le chemin une fois la solution trouvée
    parents = {}

    # Exploration de la file
    while file_attentes:
        
        NOEUDS += 1
        # Récupère le premier état de la file
        etats = file_attentes.popleft()

        # Vérifie si l'objectif est atteint
        if etats == objectif:

            # Reconstruction du chemin solution
            chemin = []

            while objectif in parents:
                chemin.append(objectif)
                objectif = parents[objectif]

            chemin.append(etat_initial_tuple)

            # Replace les états dans le bon ordre
            chemin.reverse()

            return chemin, NOEUDS

        # Explore tous les voisins de l'état courant
        for voisin in voisins(etats, n):

            # Ignore les états déjà explorés
            if voisin not in visites:

                # Marque le voisin comme visité
                visites.add(voisin)

                # Mémorise son parent
                parents[voisin] = etats

                # Ajoute le voisin à la fin de la file
                file_attentes.append(voisin)

    # Aucun chemin n'a été trouvé
    return None



def Manhattan(grille:tuple[int], n:int):
    """
    Calcul la distance de Manhattan d'une grille

    Args:
        grille(tuple[int]): Etat actuelle du taquin
        n(int): taille de la grille

    Retourne:
        int: Distance de Manhattan
    """

    # Initialise distance a 0
    distance = 0

    # Parcours toute la grille
    for position, valeur in enumerate(grille):

        # Retire 0 dans les tuiles a gerer
        if valeur == 0:
            continue
        
        # Calcule les numeros de la liste et de la colonne de la position actuelle
        ligne = position // n
        colonne = position % n

        # Calcul les numeros de la ligne et de la colonne des valeurs a chaque itérations
        ligne_obj = (valeur - 1) // n   
        colonne_obj = (valeur - 1) % n

        # Calcul la distance de Manhattan
        distance += abs(ligne - ligne_obj) + abs(colonne - colonne_obj)

    return distance




def A_star(etat_initial: tuple):
    """
    Résout un taquin avec l'algorithme A*, avec heuristique Manhattan
    calculée de façon incrémentale (delta) plutôt que recalculée
    entièrement à chaque voisin généré.

    Args:
        etat_initial (tuple[int]): État initial du taquin.

    Returns:
        tuple(list[tuple[int]] | None, int): (chemin, NOEUDS)
    """
    n = int(len(etat_initial) ** 0.5)
    global NOEUDS

    objectif = tuple(range(1, n * n)) + (0,)

    heap = []
    g = {etat_initial: 0}
    parent = {}
    closed = set()

    # Dictionnaire qui mémorise le h déjà calculé pour chaque état,
    # pour permettre le calcul incrémental des voisins
    h_connu = {}

    h0 = Manhattan(etat_initial, n)  # seul calcul complet, une fois au départ
    h_connu[etat_initial] = h0

    heapq.heappush(heap, (h0, 0, etat_initial))

    while heap:
        f, _, etat = heapq.heappop(heap)

        if etat in closed:
            continue

        NOEUDS += 1

        if etat == objectif:
            chemin = []
            while etat in parent:
                chemin.append(etat)
                etat = parent[etat]
            chemin.append(etat_initial)
            chemin.reverse()
            return chemin, NOEUDS

        closed.add(etat)
        g_actuel = g[etat]
        h_actuel = h_connu[etat]  # h déjà calculé, pas de recalcul

        pos_vide = etat.index(0)

        for voisin_pos in positions_voisines(pos_vide, n):
            valeur_tuile = etat[voisin_pos]  # tuile qui va glisser dans le vide

            # --- Delta Manhattan : seule la tuile déplacée change ---
            ancienne_contrib = manhattan_case(valeur_tuile, voisin_pos, n)
            nouvelle_contrib = manhattan_case(valeur_tuile, pos_vide, n)
            h_voisin = h_actuel - ancienne_contrib + nouvelle_contrib

            voisin = echanger(etat, pos_vide, voisin_pos)

            if voisin in closed:
                continue

            nouveau_g = g_actuel + 1

            if voisin not in g or nouveau_g < g[voisin]:
                g[voisin] = nouveau_g
                parent[voisin] = etat
                h_connu[voisin] = h_voisin  # mémorise le h incrémental

                heapq.heappush(heap, (nouveau_g + h_voisin, nouveau_g, voisin))

    return None, NOEUDS


def manhattan_case(valeur, position, n):
    """
    Calcule la contribution d'une seule tuile à la distance de Manhattan.
    Utilisé pour la mise à jour incrémentale de l'heuristique (on ne
    recalcule que ce qui change après un mouvement, pas toute la grille).

    Args:
        valeur (int): la tuile concernée (0 = vide, ignoré).
        position (int): position (index 1D) de cette tuile.
        n (int): taille de la grille.

    Retourne:
        int: distance de Manhattan de cette tuile seule.
    """
    if valeur == 0:
        return 0
    ligne = position // n
    colonne = position % n
    ligne_obj = (valeur - 1) // n
    colonne_obj = (valeur - 1) % n
    return abs(ligne - ligne_obj) + abs(colonne - colonne_obj)


def conflit_ligne(grille, n, ligne):
    """
    Calcule les conflits linéaires uniquement pour UNE ligne donnée
    (au lieu de toute la grille). Utilisé pour la mise à jour
    incrémentale : après un mouvement, seules 1 ou 2 lignes/colonnes
    sont réellement affectées.

    Args:
        grille (tuple[int]): état courant.
        n (int): taille de la grille.
        ligne (int): indice de la ligne à analyser.

    Retourne:
        int: nombre de conflits (déjà multiplié par 2) sur cette ligne.
    """
    conflit = 0
    valeur_verifiable = []
    for colonne in range(n):
        valeur = grille[ligne * n + colonne]
        if valeur != 0 and ligne == (valeur - 1) // n:
            valeur_verifiable.append(valeur)
    for i in range(len(valeur_verifiable)):
        for j in range(i + 1, len(valeur_verifiable)):
            if (valeur_verifiable[i] - 1) % n > (valeur_verifiable[j] - 1) % n:
                conflit += 2
    return conflit


def conflit_colonne(grille, n, colonne):
    """
    Calcule les conflits linéaires uniquement pour UNE colonne donnée.
    Symétrique de conflit_ligne, en vertical.

    Args:
        grille (tuple[int]): état courant.
        n (int): taille de la grille.
        colonne (int): indice de la colonne à analyser.

    Retourne:
        int: nombre de conflits (déjà multiplié par 2) sur cette colonne.
    """
    conflit = 0
    valeur_verifiable = []
    for ligne in range(n):
        valeur = grille[ligne * n + colonne]
        if valeur != 0 and (valeur - 1) % n == colonne:
            valeur_verifiable.append(valeur)
    for i in range(len(valeur_verifiable)):
        for j in range(i + 1, len(valeur_verifiable)):
            if (valeur_verifiable[i] - 1) // n > (valeur_verifiable[j] - 1) // n:
                conflit += 2
    return conflit


def conflit_lineaire(grille:tuple[int], n:int):
    """
    Calcule le nombre de conflits linéaires d'un état.

    Deux tuiles sont en conflit linéaire lorsqu'elles appartiennent à
    leur ligne (ou colonne) finale mais que leur ordre est inversé.
    Chaque conflit ajoute un coût de 2 à l'heuristique.

    Args:
        grille (tuple[int]):
            État courant du taquin.
        n (int):
            Taille de la grille.

    Retourne:
        int:
            Nombre total de conflits linéaires.
    """

    # Initialisation du nombre de conflits
    conflit = 0

    # Analyse des lignes
    for ligne in range(n):

        # Contient uniquement les tuiles appartenant à leur ligne finale
        valeur_verifiable = []

        for colonne in range(n):
            position = ligne * n + colonne
            valeur = grille[position]

            # On ne conserve que les tuiles déjà dans leur ligne cible
            if valeur != 0 and ligne == (valeur - 1) // n:
                valeur_verifiable.append(valeur)

        # Recherche des inversions dans cette ligne
        for i in range(len(valeur_verifiable)):
            for j in range(i + 1, len(valeur_verifiable)):

                # Si l'ordre des colonnes finales est inversé,
                # les deux tuiles sont en conflit
                if (valeur_verifiable[i] - 1) % n > (valeur_verifiable[j] - 1) % n:
                    conflit += 2

    # Analyse des colonnes
    for colonne in range(n):

        # Contient uniquement les tuiles appartenant à leur colonne finale
        valeur_verifiable = []

        for ligne in range(n):
            position = ligne * n + colonne
            valeur = grille[position]

            # On ne conserve que les tuiles déjà dans leur colonne cible
            if valeur != 0 and (valeur - 1) % n == colonne:
                valeur_verifiable.append(valeur)

        # Recherche des inversions dans cette colonne
        for i in range(len(valeur_verifiable)):
            for j in range(i + 1, len(valeur_verifiable)):

                # Si l'ordre des lignes finales est inversé,
                # les deux tuiles sont en conflit
                if (valeur_verifiable[i] - 1) // n > (valeur_verifiable[j] - 1) // n:
                    conflit += 2

    return conflit


def heuristique(grille, n):
    """
    Calcule l'heuristique utilisée par IDA*.
    Cette heuristique correspond à la somme de :
        - la distance de Manhattan ;
        - les conflits linéaires.

    Args:
        grille (tuple[int]):
            État courant du taquin.
        n (int):
            Taille de la grille.

    Retourne:
        int:
            Valeur de l'heuristique.
    """

    return Manhattan(grille, n) + conflit_lineaire(grille, n)


# Objet spécial indiquant que la solution a été trouvée
FOUND = object()

def DFSxA_star(grille, g, seuil, chemin, objectif, n, h_actuel, pos_vide_precedente):
    """
    Effectue une recherche en profondeur limitée par un seuil f = g + h.
    Cœur de l'algorithme IDA*.

    Optimisations par rapport à la version précédente :
    - h_actuel est calculé de façon incrémentale par l'appelant (delta
      Manhattan + delta conflits linéaires), au lieu d'être recalculé
      entièrement à chaque nœud.
    - Les cycles ne sont plus détectés en vérifiant 'voisin in chemin'
      (coût O(profondeur) par voisin), mais simplement en interdisant
      d'annuler le tout dernier mouvement (coût O(1)). 'chemin' n'est
      conservé que pour reconstruire la solution finale.

    Args:
        grille (tuple[int]): état actuellement exploré.
        g (int): coût réel depuis l'état initial.
        seuil (int): valeur maximale autorisée pour f = g + h.
        chemin (list[tuple[int]]): chemin parcouru, pour reconstruction
            de la solution (ne sert plus à détecter les cycles).
        objectif (tuple[int]): état final recherché.
        n (int): taille de la grille.
        h_actuel (int): heuristique déjà calculée pour 'grille' (évite
            de la recalculer entièrement ici).
        pos_vide_precedente (int | None): position du vide juste avant
            le dernier mouvement, pour interdire de l'annuler immédiatement.

    Retourne:
        FOUND si la solution est trouvée, sinon la plus petite valeur
        de f dépassant le seuil courant.
    """
    global NOEUDS
    NOEUDS += 1

    # f = g + h, avec h déjà connu (plus de recalcul complet ici)
    f = g + h_actuel

    if f > seuil:
        return f

    if grille == objectif:
        return FOUND

    minimum = float("inf")
    pos_vide = grille.index(0)

    for voisin_pos in positions_voisines(pos_vide, n):

        # Interdit uniquement d'annuler le tout dernier mouvement
        # (remplace l'ancien "if voisin in chemin", bien plus coûteux)
        if voisin_pos == pos_vide_precedente:
            continue

        valeur_tuile = grille[voisin_pos]  # tuile qui va glisser dans le vide

        # --- Delta Manhattan : seule la tuile déplacée change de contribution ---
        ancienne_manhattan = manhattan_case(valeur_tuile, voisin_pos, n)
        nouvelle_manhattan = manhattan_case(valeur_tuile, pos_vide, n)
        delta_manhattan = nouvelle_manhattan - ancienne_manhattan

        # --- Delta conflits linéaires : seules la/les ligne(s) et
        # colonne(s) concernées par le mouvement peuvent changer ---
        ligne_vide, col_vide = divmod(pos_vide, n)
        ligne_voisin, col_voisin = divmod(voisin_pos, n)

        if ligne_vide == ligne_voisin:
            # Mouvement horizontal : la ligne est commune,
            # mais 2 colonnes différentes sont concernées
            avant = (conflit_ligne(grille, n, ligne_vide)
                     + conflit_colonne(grille, n, col_vide)
                     + conflit_colonne(grille, n, col_voisin))
        else:
            # Mouvement vertical : la colonne est commune,
            # mais 2 lignes différentes sont concernées
            avant = (conflit_colonne(grille, n, col_vide)
                     + conflit_ligne(grille, n, ligne_vide)
                     + conflit_ligne(grille, n, ligne_voisin))

        # Construit le nouvel état (échange vide <-> tuile)
        nouvel_etat = echanger(grille, pos_vide, voisin_pos)

        if ligne_vide == ligne_voisin:
            apres = (conflit_ligne(nouvel_etat, n, ligne_vide)
                      + conflit_colonne(nouvel_etat, n, col_vide)
                      + conflit_colonne(nouvel_etat, n, col_voisin))
        else:
            apres = (conflit_colonne(nouvel_etat, n, col_vide)
                      + conflit_ligne(nouvel_etat, n, ligne_vide)
                      + conflit_ligne(nouvel_etat, n, ligne_voisin))

        delta_conflit = apres - avant

        # Heuristique du voisin = heuristique actuelle + les deux deltas
        nouveau_h = h_actuel + delta_manhattan + delta_conflit

        chemin.append(nouvel_etat)

        resultat = DFSxA_star(nouvel_etat, g + 1, seuil, chemin, objectif,
                               n, nouveau_h, pos_vide)

        if resultat is FOUND:
            return FOUND

        minimum = min(minimum, resultat)

        chemin.pop()

    return minimum




def IDA_star(grille, n):
    """
    Résout un taquin à l'aide de l'algorithme IDA*, avec heuristique
    calculée de façon incrémentale à chaque nœud (voir DFSxA_star).

    Args:
        grille (tuple[int]): état initial du taquin.
        n (int): taille de la grille.

    Retourne:
        tuple(list[tuple[int]] | None, int):
            (chemin, NOEUDS) où chemin est la solution ou None,
            et NOEUDS le nombre de nœuds explorés.
    """
    global NOEUDS

    objectif = tuple(list(range(1, n * n)) + [0])

    # Calcul complet de l'heuristique initiale (une seule fois, pas un
    # problème de performance puisque ça n'arrive qu'une fois par recherche)
    h_initial = Manhattan(grille, n) + conflit_lineaire(grille, n)
    seuil = h_initial

    while True:
        chemin = [grille]

        # pos_vide_precedente=None : aucun mouvement précédent au départ,
        # donc rien à interdire lors du premier niveau de récursion
        resultat = DFSxA_star(grille, 0, seuil, chemin, objectif, n,
                               h_initial, None)

        if resultat is FOUND:
            return chemin, NOEUDS

        if resultat == float("inf"):
            return None, NOEUDS

        seuil = resultat



def BFS_deplacer_vide(etat, position_visee, verrou, n):
    """
    Trouve le plus court chemin pour amener le vide (0) de sa position
    actuelle jusqu'à 'position_visee', sans jamais passer par une case
    présente dans 'verrou' (cases déjà résolues, à ne plus toucher).

    Args:
        etat: état courant du puzzle (liste 1D d'entiers).
        position_visee: index de la position où l'on veut amener le vide.
        verrou: ensemble des positions interdites (déjà verrouillées).
        n: taille du puzzle (n x n).

    Returns:
        Liste d'indices représentant le chemin du vide, du départ jusqu'à
        position_visee (inclus). None si aucun chemin n'existe.
    """
    position_actuelle = etat.index(0)  # position actuelle du vide

    # Cas trivial : déjà à la bonne place
    if position_actuelle == position_visee:
        return [position_actuelle]

    # BFS classique (parcours en largeur) pour garantir le chemin le plus court
    file = [position_actuelle]
    visite = {position_actuelle}
    parent = {}  # pour reconstruire le chemin une fois la cible atteinte

    while file:
        p = file.pop(0)  # défile le prochain nœud (FIFO = largeur d'abord)

        if p == position_visee:
            # Reconstruction du chemin en remontant les parents
            chemin = []
            while p in parent:
                chemin.append(p)
                p = parent[p]
            chemin.append(position_actuelle)  # ajoute le point de départ
            chemin.reverse()                   # remet dans l'ordre départ -> arrivée
            return chemin

        # Explore les voisins valides, non visités et non verrouillés
        for voisin in positions_voisines(p, n):
            if voisin not in verrou and voisin not in visite:
                visite.add(voisin)
                parent[voisin] = p
                file.append(voisin)

    # Aucun chemin trouvé : le vide est bloqué par 'verrou'
    return None


def prochain_pas_case(pos_valeur, position_cible, verrou, n):
    """
    Calcule le prochain pas réel vers position_cible pour une tuile
    actuellement en pos_valeur, via un BFS qui respecte 'verrou'.

    Contrairement à une simple comparaison de direction (haut/bas/gauche/
    droite), cette fonction trouve un chemin même s'il faut contourner
    un obstacle (case verrouillée) en zigzag.

    Args:
        pos_valeur: position actuelle de la tuile à déplacer.
        position_cible: position finale visée pour cette tuile.
        verrou: ensemble des positions interdites.
        n: taille du puzzle (n x n).

    Returns:
        Indice de la prochaine case vers laquelle amener le vide pour
        pousser la tuile d'un cran. None si déjà arrivé ou si aucun
        chemin n'existe.
    """
    # Cas trivial : la tuile est déjà à sa position finale
    if pos_valeur == position_cible:
        return None

    # BFS pour trouver le plus court chemin entre la tuile et sa cible
    file = [pos_valeur]
    visite = {pos_valeur}
    parent = {}

    while file:
        p = file.pop(0)

        if p == position_cible:
            # Reconstruction du chemin complet (cible -> ... -> pos_valeur)
            chemin = [p]
            while chemin[-1] != pos_valeur:
                chemin.append(parent[chemin[-1]])
            chemin.reverse()  # remet dans l'ordre pos_valeur -> position_cible

            # On ne renvoie que le 1er pas : c'est là qu'il faut amener
            # le vide pour pousser la tuile d'une case vers sa cible
            return chemin[1]

        for v in positions_voisines(p, n):
            if v not in verrou and v not in visite:
                visite.add(v)
                parent[v] = p
                file.append(v)

    # Aucun chemin trouvé : la tuile est isolée par 'verrou'
    return None


def appliquer_chemin(etat, chemin, mouvements):
    """
    Applique une séquence de positions successives du vide en effectuant
    les échanges correspondants dans 'etat', et enregistre chaque état
    intermédiaire dans 'mouvements' (utile pour l'affichage final).

    Args:
        etat: état courant du puzzle (modifié en place).
        chemin: liste d'indices consécutifs représentant le trajet du vide
                (chaque paire d'indices successifs doit être adjacente).
        mouvements: liste accumulant chaque état intermédiaire du puzzle.
    """
    # Parcours du chemin pas à pas : le vide avance d'une case à chaque étape
    for i in range(1, len(chemin)):
        pos_actuelle = chemin[i - 1]
        pos_suivante = chemin[i]

        # Échange du vide avec la case suivante du chemin
        etat[pos_actuelle], etat[pos_suivante] = etat[pos_suivante], etat[pos_actuelle]

        # Sauvegarde une copie de l'état à cette étape, pour rejouer/afficher
        # la résolution pas à pas
        mouvements.append(list(etat))


def deplacer_case_vers(etat, valeur, position_cible, verrou, mouvements, n):
    """
    Déplace la tuile 'valeur' jusqu'à 'position_cible', sans jamais
    passer par une position verrouillée.

    Principe : tant que la tuile n'est pas à sa place, on calcule où
    amener le vide pour la pousser d'un cran, on y déplace le vide via
    BFS, puis on échange vide/tuile. On répète jusqu'à ce que la tuile
    atteigne sa position finale.

    Args:
        etat: état courant du puzzle (liste 1D, modifiée en place).
        valeur: la tuile à déplacer.
        position_cible: position finale visée pour cette tuile.
        verrou: ensemble des positions interdites (déjà résolues).
        mouvements: liste accumulant chaque état intermédiaire.
        n: taille du puzzle (n x n).
    """
    while etat.index(valeur) != position_cible:
        pos_valeur = etat.index(valeur)

        # 1. Où amener le vide pour pousser la tuile d'un cran ?
        pos_vide_visee = prochain_pas_case(pos_valeur, position_cible, verrou, n)
        if pos_vide_visee is None:
            raise Exception(f"Aucun chemin pour déplacer la valeur {valeur} vers {position_cible}")

        # 2. BFS pour amener le vide jusque là (verrou temporaire : on interdit
        #    aussi de passer par pos_valeur pour ne pas déplacer la tuile trop tôt)
        verrou_temp = verrou | {pos_valeur}
        chemin_blanc = BFS_deplacer_vide(etat, pos_vide_visee, verrou_temp, n)

        if chemin_blanc is None:
            # Debug utile pour diagnostiquer un blocage : affiche l'état
            # complet du puzzle au moment où le vide n'a plus d'issue
            afficher_taquin(etat, n)
            raise Exception("Impossible d'amener le vide, vérifie 'verrou'")

        appliquer_chemin(etat, chemin_blanc, mouvements)

        # 3. Le vide est maintenant juste à côté de la tuile : on échange
        #    pour la faire avancer d'un cran vers sa cible
        pos_vide = etat.index(0)
        etat[pos_vide], etat[pos_valeur] = etat[pos_valeur], etat[pos_vide]
        mouvements.append(list(etat))


def valeur_attendue(ligne, col, n):
    """
    Retourne la valeur qui doit se trouver à la position (ligne, col)
    dans la grille résolue (état objectif du taquin).

    La grille résolue contient 1, 2, 3, ..., n²-1 dans l'ordre, et 0
    (le vide) tout en bas à droite.

    Args:
        ligne: indice de ligne (0-indexé).
        col: indice de colonne (0-indexé).
        n: taille du puzzle (n x n).

    Returns:
        La valeur attendue à cette position dans l'état résolu.
    """
    if ligne * n + col == n * n - 1:
        return 0  # dernière case de la grille : c'est le vide
    return ligne * n + col + 1


def deplacer_blanc_vers(etat, position_visee, verrou, mouvements, n):
    """
    Amène le vide directement à une position précise via BFS, puis
    applique le chemin trouvé sur l'état.

    Contrairement à deplacer_case_vers, ceci ne déplace pas une tuile
    en particulier : on cherche juste à repositionner le vide lui-même.

    Args:
        etat: état courant du puzzle (modifié en place).
        position_visee: position où l'on veut amener le vide.
        verrou: ensemble des positions interdites.
        mouvements: liste accumulant chaque état intermédiaire.
        n: taille du puzzle (n x n).
    """
    chemin = BFS_deplacer_vide(etat, position_visee, verrou, n)
    if chemin is None:
        raise Exception(f"Impossible d'amener le vide en {position_visee}")
    appliquer_chemin(etat, chemin, mouvements)


def echange_vide_case(etat, position_voisine, mouvements):
    """
    Échange le vide avec une case adjacente (mouvement unique, direct).

    À n'utiliser que lorsque 'position_voisine' est réellement adjacente
    à la position actuelle du vide (aucune vérification n'est faite ici).

    Args:
        etat: état courant du puzzle (modifié en place).
        position_voisine: position adjacente avec laquelle échanger le vide.
        mouvements: liste accumulant chaque état intermédiaire.
    """
    pos_blanc = etat.index(0)
    etat[pos_blanc], etat[position_voisine] = etat[position_voisine], etat[pos_blanc]
    mouvements.append(list(etat))


def placer_ligne(etat, ligne, col_debut, taille, verrou, mouvements, n):
    """
    Place et verrouille toute une ligne de la grille, de gauche à droite,
    sauf les 2 dernières cases qui sont traitées ensemble (voir
    placer_dernier_duo_ligne) pour éviter de se bloquer mutuellement.

    Args:
        etat: état courant du puzzle (modifié en place).
        ligne: indice de la ligne à placer.
        col_debut: indice de la première colonne de la zone active.
        taille: largeur de la zone active à traiter.
        verrou: ensemble des positions déjà résolues (modifié en place).
        mouvements: liste accumulant chaque état intermédiaire.
        n: taille du puzzle (n x n).
    """
    global NOEUDS
    # On place les cases une par une, sauf les 2 dernières de la ligne
    for col in range(col_debut, col_debut + taille - 2):
        valeur_cible = valeur_attendue(ligne, col, n)
        position_cible = ligne * n + col

        # Si la case contient déjà la bonne valeur, rien à faire
        if etat[position_cible] == valeur_cible:
            verrou.add(position_cible)
            continue
        
        NOEUDS +=1
        deplacer_case_vers(etat, valeur_cible, position_cible, verrou, mouvements, n)
        verrou.add(position_cible)  # cette case ne sera plus jamais touchée

    # Les 2 dernières cases de la ligne nécessitent une manœuvre spéciale
    placer_dernier_duo_ligne(etat, ligne, col_debut, taille, verrou, mouvements, n)


def placer_dernier_duo_ligne(etat, ligne, col_debut, taille, verrou, mouvements, n):
    """
    Place les 2 dernières cases d'une ligne (impossibles à placer
    indépendamment sans risquer de défaire l'une en plaçant l'autre).

    Technique : on place temporairement les 2 valeurs l'une au-dessus de
    l'autre (dans la ligne suivante, encore libre), puis on effectue une
    manœuvre de rotation en 2 échanges directs du vide pour les faire
    glisser simultanément dans leurs positions finales.

    Args:
        etat: état courant du puzzle (modifié en place).
        ligne: indice de la ligne concernée.
        col_debut: indice de la première colonne de la zone active.
        taille: largeur de la zone active.
        verrou: ensemble des positions déjà résolues (modifié en place).
        mouvements: liste accumulant chaque état intermédiaire.
        n: taille du puzzle (n x n).
    """
    col1 = col_debut + taille - 2   # avant-dernière colonne
    col2 = col_debut + taille - 1   # dernière colonne

    pos1 = ligne * n + col1   # position finale de valeur1 (X)
    pos2 = ligne * n + col2   # position finale de valeur2 (Y)
    valeur1 = valeur_attendue(ligne, col1, n)
    valeur2 = valeur_attendue(ligne, col2, n)

    # Positions temporaires dans la ligne suivante (encore non verrouillée) :
    # Y est stocké juste au-dessus de sa case finale (= pos1),
    # X est stocké une ligne plus bas, à côté de Y
    pos_temp_valeur2 = ligne * n + col1
    pos_temp_valeur1 = (ligne + 1) * n + col1

    # Court-circuit : si les 2 cases sont déjà correctes, rien à faire
    if etat[pos1] == valeur1 and etat[pos2] == valeur2:
        verrou.add(pos1)
        verrou.add(pos2)
        return

    # 1. Placer Y (valeur2) à sa position temporaire
    deplacer_case_vers(etat, valeur2, pos_temp_valeur2, verrou, mouvements, n)
    verrou_avec_Y = verrou | {pos_temp_valeur2}

    # 2. Placer X (valeur1) à sa position temporaire, sans déranger Y.
    #    En cas de blocage (aucun chemin trouvé), on retente en passant
    #    d'abord X par la dernière case de la grille comme détour.
    try:
        deplacer_case_vers(etat, valeur1, pos_temp_valeur1, verrou_avec_Y, mouvements, n)
    except:
        deplacer_case_vers(etat, valeur1, n**2 - 1, verrou, mouvements, n)
        deplacer_case_vers(etat, valeur2, pos_temp_valeur2, verrou, mouvements, n)
        deplacer_case_vers(etat, valeur1, pos_temp_valeur1, verrou_avec_Y, mouvements, n)

    # 3. Amener le vide juste au-dessus de sa position finale (pos2)
    verrou_final = verrou | {pos_temp_valeur2, pos_temp_valeur1}
    deplacer_blanc_vers(etat, pos2, verrou_final, mouvements, n)

    # 4. Les 2 mouvements "magiques" : cette séquence précise fait glisser
    #    X et Y simultanément dans leurs positions finales respectives
    echange_vide_case(etat, pos1, mouvements)              # Y glisse en pos2
    echange_vide_case(etat, pos_temp_valeur1, mouvements)  # X glisse en pos1

    verrou.add(pos1)
    verrou.add(pos2)


def placer_colonne(etat, ligne_debut, colonne, taille, verrou, mouvements, n):
    """
    Place et verrouille toute une colonne de la grille, de haut en bas,
    sauf les 2 dernières cases traitées ensemble (voir
    placer_dernier_duo_colonne). Symétrique de placer_ligne, en vertical.

    Args:
        etat: état courant du puzzle (modifié en place).
        ligne_debut: indice de la première ligne de la zone active.
        colonne: indice de la colonne à placer.
        taille: hauteur de la zone active à traiter.
        verrou: ensemble des positions déjà résolues (modifié en place).
        mouvements: liste accumulant chaque état intermédiaire.
        n: taille du puzzle (n x n).
    """
    global NOEUDS
    for ligne in range(ligne_debut, ligne_debut + taille - 2):
        valeur_cible = valeur_attendue(ligne, colonne, n)
        position_cible = ligne * n + colonne

        # Si la case contient déjà la bonne valeur, rien à faire
        if etat[position_cible] == valeur_cible:
            verrou.add(position_cible)
            continue

        NOEUDS +=1

        deplacer_case_vers(etat, valeur_cible, position_cible, verrou, mouvements, n)
        verrou.add(position_cible)

    # Les 2 dernières cases de la colonne nécessitent une manœuvre spéciale
    placer_dernier_duo_colonne(etat, ligne_debut, colonne, taille, verrou, mouvements, n)


def placer_dernier_duo_colonne(etat, ligne_debut, colonne, taille, verrou, mouvements, n):
    """
    Place les 2 dernières cases d'une colonne (symétrique verticale de
    placer_dernier_duo_ligne).

    Technique identique : placement temporaire côte à côte dans la colonne
    suivante (encore libre), puis manœuvre de rotation en 2 échanges
    directs du vide.

    Args:
        etat: état courant du puzzle (modifié en place).
        ligne_debut: indice de la première ligne de la zone active.
        colonne: indice de la colonne concernée.
        taille: hauteur de la zone active.
        verrou: ensemble des positions déjà résolues (modifié en place).
        mouvements: liste accumulant chaque état intermédiaire.
        n: taille du puzzle (n x n).
    """
    ligne1 = ligne_debut + taille - 2  # avant-dernière ligne
    ligne2 = ligne_debut + taille - 1  # dernière ligne

    pos1 = ligne1 * n + colonne  # position finale de valeur1 (X)
    pos2 = ligne2 * n + colonne  # position finale de valeur2 (Y)
    valeur1 = valeur_attendue(ligne1, colonne, n)
    valeur2 = valeur_attendue(ligne2, colonne, n)

    # Positions temporaires dans la colonne suivante (encore non verrouillée) :
    # Y est stocké juste à côté de sa case finale (= pos1),
    # X est stocké une colonne plus loin, à côté de Y
    pos_temp_valeur2 = ligne1 * n + colonne
    pos_temp_valeur1 = ligne1 * n + (colonne + 1)

    # Court-circuit : si les 2 cases sont déjà correctes, rien à faire
    if etat[pos1] == valeur1 and etat[pos2] == valeur2:
        verrou.add(pos1)
        verrou.add(pos2)
        return

    # 1. Placer Y (valeur2) à sa position temporaire
    deplacer_case_vers(etat, valeur2, pos_temp_valeur2, verrou, mouvements, n)
    verrou_avec_Y = verrou | {pos_temp_valeur2}

    # 2. Placer X (valeur1) à sa position temporaire, sans déranger Y.
    #    Repli en cas de blocage : détour par la dernière case de la grille.
    try:
        deplacer_case_vers(etat, valeur1, pos_temp_valeur1, verrou_avec_Y, mouvements, n)
    except:
        deplacer_case_vers(etat, valeur1, n**2 - 1, verrou, mouvements, n)
        deplacer_case_vers(etat, valeur2, pos_temp_valeur2, verrou, mouvements, n)
        deplacer_case_vers(etat, valeur1, pos_temp_valeur1, verrou_avec_Y, mouvements, n)

    # 3. Amener le vide juste à côté de sa position finale (pos2)
    verrou_final = verrou | {pos_temp_valeur2, pos_temp_valeur1}
    deplacer_blanc_vers(etat, pos2, verrou_final, mouvements, n)

    # 4. Les 2 mouvements "magiques" : X et Y glissent simultanément
    #    dans leurs positions finales respectives
    echange_vide_case(etat, pos1, mouvements)              # Y glisse en pos2
    echange_vide_case(etat, pos_temp_valeur1, mouvements)  # X glisse en pos1

    verrou.add(pos1)
    verrou.add(pos2)



def glouton(etat, n):
    """
    Résout un taquin n x n (n > 3) via un algorithme glouton "couche par
    couche" : place et verrouille une ligne puis une colonne à chaque
    itération (méthode de l'oignon), jusqu'à ce qu'il ne reste plus
    qu'une sous-grille 3x3, résolue exactement via BFS.

    Args:
        etat: état initial du puzzle (liste 1D d'entiers, 0 = vide).
        n: taille du puzzle (n x n).

    Returns:
        Liste d'états successifs (liste de listes) menant de l'état
        initial à l'état résolu. None si la sous-grille finale 3x3
        s'avère insoluble (ne devrait pas arriver si la résolubilité
        globale a déjà été vérifiée en amont).
    """

    global NOEUDS

    verrou = set()                  # positions déjà résolues, à ne plus toucher
    mouvements = [list(etat)]       # trace de tous les états successifs

    # Coordonnées du coin supérieur gauche de la zone encore active
    premiere_ligne = 0
    premiere_colonne = 0
    taille = n                      # taille de la zone active (rétrécit à chaque tour)

    # --- Épluchage en couches : on place une ligne puis une colonne,
    # et on rétrécit la zone active d'un cran à chaque itération,
    # jusqu'à ce qu'il ne reste plus qu'un carré 3x3 ---


    while taille > 3:
        placer_ligne(etat, premiere_ligne, premiere_colonne, taille, verrou, mouvements, n)
        premiere_ligne += 1  # la zone active perd sa ligne du haut

        placer_colonne(etat, premiere_ligne, premiere_colonne, taille - 1, verrou, mouvements, n)
        premiere_colonne += 1  # la zone active perd sa colonne de gauche

        taille -= 1  # la zone active a rétréci de 1 dans les deux dimensions

    # --- Extraction de la sous-grille 3x3 restante ---
    sous_grille = [
        [etat[l * n + c] for c in range(premiere_colonne, premiere_colonne + taille)]
        for l in range(premiere_ligne, premiere_ligne + taille)
    ]

    # --- Remapping des valeurs restantes vers 0..taille²-1 ---
    # Les valeurs de la sous-grille ne sont pas 0,1,2... (ce sont les
    # valeurs restantes du puzzle original), donc on les retraduit
    # temporairement en gardant leur ordre relatif, pour pouvoir
    # réutiliser l'algorithme BFS standard.
    valeurs_restantes = sorted(v for row in sous_grille for v in row if v != 0)
    mapping = {v: i + 1 for i, v in enumerate(valeurs_restantes)}
    mapping[0] = 0  # le vide reste le vide
    mapping_inverse = {i: v for v, i in mapping.items()}  # pour retraduire ensuite

    sous_grille_mappee = [[mapping[v] for v in row] for row in sous_grille]
    plate = sum(sous_grille_mappee, [])  # aplatit en liste 1D "propre"

    # --- Résolution de la sous-grille 3x3 "propre" via BFS ---
    if taille == 3:
        chemin_sub, NOEUDS_BFS = BFS(plate)

    if chemin_sub is None:
        return None  # sous-puzzle insoluble (ne devrait pas arriver normalement)

    # --- Retraduction et fusion de chaque état intermédiaire dans l'état global ---
    # On saute le premier élément de chemin_sub (l'état de départ du
    # sous-puzzle), déjà présent dans mouvements via l'épluchage précédent.
    for etat_sub_mappe in chemin_sub[1:]:
        # Retraduit les valeurs "propres" vers les vraies valeurs du puzzle
        etat_sub_original = [mapping_inverse[v] for v in etat_sub_mappe]

        # Part de l'état global figé (couches déjà résolues incluses)
        nouvel_etat = list(etat)

        # Écrase uniquement la zone 3x3 avec les valeurs de cette étape
        idx = 0
        for l in range(premiere_ligne, premiere_ligne + taille):
            for c in range(premiere_colonne, premiere_colonne + taille):
                nouvel_etat[l * n + c] = etat_sub_original[idx]
                idx += 1

        mouvements.append(nouvel_etat)
    
    NOEUDS = NOEUDS + NOEUDS_BFS

    return mouvements, NOEUDS



#  =====================  Fonction principale  ===============================



def taquin_nxn(puzzle: list[list[int]], afficher_progression: bool = True):
    """Résout un taquin n x n.

    Args:
        puzzle: Matrice n x n d'entiers (0 = case vide).
        afficher_progression: si False, désactive le chronomètre affiché
            en direct dans la console (utile pour les benchmarks).

    Returns:
        Tuple (chemin, NOEUDS) où chemin est la liste des états menant
        à la solution (None si insoluble), et NOEUDS le nombre de noeuds
        explorés par l'algorithme.
    """
    n = len(puzzle)
    etat_initial_list = sum(puzzle, [])

    liste_grille_sans_0 = [element for element in etat_initial_list if element != 0]
    nbr_inv = nombre_inversion(liste_grille_sans_0)

    if n % 2 == 1:
        if nbr_inv % 2 != 0:
            print("ce n'est pas resoluble")
            return None, 0
    else:
        position0 = etat_initial_list.index(0)
        ligne_depuis_haut = position0 // n
        r = n - ligne_depuis_haut
        if (nbr_inv + r) % 2 == 0:
            return None, 0

    debut = time.perf_counter()
    stop_event = threading.Event()

    if afficher_progression:
        thread = threading.Thread(target=afficher_timer, args=(debut, stop_event))
        thread.daemon = True
        thread.start()

    try:
        global NOEUDS
        NOEUDS = 0

        if n == 3:
            chemin, NOEUDS = BFS(etat_initial_list)
        elif n == 4:
            etat_initial_tuple = tuple(etat_initial_list)
            chemin, NOEUDS = A_star(etat_initial_tuple)
        elif n == 5:
            etat_initial_tuple = tuple(etat_initial_list)
            chemin, NOEUDS = IDA_star(etat_initial_tuple, n)
        elif n > 5:
            chemin, NOEUDS = glouton(etat_initial_list, n)
    finally:
        if afficher_progression:
            stop_event.set()
            thread.join()

    if afficher_progression:
        print()
    return chemin, NOEUDS



def generer_puzzle(n, nb_coups, seed=None):
    """
    Génère un puzzle taquin n x n mélangé mais garanti résoluble, en
    partant de l'état résolu et en appliquant nb_coups déplacements
    légaux et aléatoires du vide.

    Args:
        n: taille du puzzle (n x n).
        nb_coups: nombre de mouvements aléatoires appliqués pour mélanger.
        seed: graine aléatoire optionnelle, pour reproduire le même mélange.

    Returns:
        Une grille 2D (liste de listes) représentant le puzzle mélangé.
    """
    if seed is not None:
        random.seed(seed)

    etat = list(range(1, n*n)) + [0]  # état résolu de départ
    blank = n*n - 1                    # position du vide (dernière case)
    dernier_move = None                # mémorise le dernier mouvement (anti-annulation)

    moves = {'U': -n, 'D': n, 'L': -1, 'R': 1}       # delta d'index par direction
    opposes = {'U': 'D', 'D': 'U', 'L': 'R', 'R': 'L'}  # direction inverse de chaque coup

    for _ in range(nb_coups):
        candidats = []
        for m, delta in moves.items():
            # Interdit d'annuler immédiatement le coup précédent
            # (ça ferait un mélange moins efficace)
            if dernier_move and m == opposes[dernier_move]:
                continue

            cible = blank + delta

            # Empêche de "sauter" d'une ligne à l'autre en bord de grille
            if m == 'L' and blank % n == 0:
                continue
            if m == 'R' and blank % n == n - 1:
                continue
            # Empêche de sortir de la grille en haut ou en bas
            if cible < 0 or cible >= n*n:
                continue

            candidats.append((m, cible))

        # Choisit un mouvement valide au hasard et l'applique
        m, cible = random.choice(candidats)
        etat[blank], etat[cible] = etat[cible], etat[blank]
        blank = cible
        dernier_move = m

    # Reconvertit la liste 1D en grille 2D pour l'utiliser dans taquine()
    return [etat[i:i+n] for i in range(0, n*n, n)]


def afficher_taquin(etat, n):
    """
    Affiche une grille de taquin de façon lisible dans la console,
    ligne par ligne, avec alignement des colonnes même quand les
    valeurs ont un nombre de chiffres différent (1, 2, 3 chiffres...).

    Args:
        etat: état du puzzle à afficher (liste 1D d'entiers).
        n: taille du puzzle (n x n).
    """
    # Largeur nécessaire = nombre de chiffres de la plus grande valeur
    largeur = len(str(n * n - 1))

    for i in range(0, len(etat), n):
        ligne = etat[i:i+n]
        # Chaque nombre est aligné à droite sur 'largeur' caractères
        print(" ".join(f"{val:>{largeur}}" for val in ligne))



#  =========================  Fonctions sur le rapport de Benchmark  ====================



def benchmark(configs: list[dict], nom_fichier_csv: str = "benchmark_resultats.csv"):
    """
    Lance plusieurs résolutions de taquin selon une liste de configurations,
    mesure leur temps d'exécution et leur nombre de mouvements, puis
    affiche un rapport comparatif et l'exporte en CSV.

    Args:
        configs: liste de dictionnaires décrivant chaque test, au format
            {"label": str, "n": int, "nb_coups": int, "seed": int|None}
        nom_fichier_csv: chemin du fichier CSV où exporter les résultats.

    Returns:
        Liste de dictionnaires contenant les résultats détaillés de
        chaque test (label, n, nb_coups, temps_reel, temps_cpu,
        nb_mouvements, resoluble).
    """
    resultats = []

    for config in configs:
        label = config["label"]
        n = config["n"]
        nb_coups = config["nb_coups"]
        seed = config.get("seed", None)

        print(f"--- Test : {label} (n={n}, nb_coups={nb_coups}, seed={seed}) ---")

        # Génère le puzzle à tester
        grille = generer_puzzle(n, nb_coups, seed=seed)

        # Mesure le temps réel (horloge murale) et le temps CPU séparément
        temps_reel_debut = time.perf_counter()
        cpu_debut = time.process_time()

        chemin,NOEUDS = taquin_nxn(grille, afficher_progression=False)

        temps_reel = time.perf_counter() - temps_reel_debut
        temps_cpu = time.process_time() - cpu_debut

        resoluble = chemin is not None
        nb_mouvements = (len(chemin) - 1) if resoluble else None

        resultats.append({
            "label": label,
            "n": n,
            "nb_coups": nb_coups,
            "seed": seed,
            "resoluble": resoluble,
            "nb_mouvements": nb_mouvements,
            "noeuds_explores": NOEUDS,          # ← nouvelle colonne
            "temps_s": round(temps_reel, 4),
        })

        statut = f"{nb_mouvements} mouvements, {NOEUDS} noeuds explorés" if resoluble else "INSOLUBLE"
        print(f"    -> {statut} | temps réel : {temps_reel:.4f}s | temps CPU : {temps_cpu:.4f}s\n")
    # --- Rapport final affiché dans la console ---
    afficher_rapport(resultats)


    return resultats


def afficher_rapport(resultats: list[dict]):
    print("=" * 95)
    print("RAPPORT DE BENCHMARK")
    print("=" * 95)
    entete = (
        f"{'Label':<20}{'n':<5}{'Coups':<8}{'Résoluble':<12}"
        f"{'Mouvements':<12}{'Noeuds':<12}{'Temps réel (s)':<16}"
    )
    print(entete)
    print("-" * len(entete))

    for r in resultats:
        print(
            f"{r['label']:<20}"
            f"{r['n']:<5}"
            f"{r['nb_coups']:<8}"
            f"{str(r['resoluble']):<12}"
            f"{str(r['nb_mouvements']):<12}"
            f"{str(r['noeuds_explores']):<12}"
            f"{r['temps_s']:<16}"
        )
    print("=" * 95)




def calculer_statistiques(resultats: list[dict]) -> dict:
    """
    Calcule des statistiques agrégées (moyenne, min, max) sur les temps
    d'exécution d'une liste de résultats de benchmark.

    Args:
        resultats: liste de dictionnaires produits par benchmark().

    Returns:
        Dictionnaire contenant les statistiques calculées.
    """
    # On ne garde que les tests réellement résolus (les insolubles
    # fausseraient la moyenne avec des temps très courts et non pertinents)
    temps = [r["temps_s"] for r in resultats if r["resoluble"]]
    

    if not temps:
        return {}

    stats = {
        "nb_tests": len(temps),
        "temps_reel_moyen": sum(temps) / len(temps),
        "temps_reel_min": min(temps),
        "temps_reel_max": max(temps),
    }
    return stats


def afficher_statistiques(stats: dict):
    """Affiche les statistiques agrégées de façon lisible."""
    if not stats:
        print("Aucun test résoluble, pas de statistiques disponibles.")
        return

    print("\n" + "=" * 50)
    print("STATISTIQUES GLOBALES")
    print("=" * 50)
    print(f"Nombre de tests résolus : {stats['nb_tests']}")
    print(f"Temps réel moyen : {stats['temps_reel_moyen']:.4f} s")
    print(f"Temps réel min   : {stats['temps_reel_min']:.4f} s")
    print(f"Temps réel max   : {stats['temps_reel_max']:.4f} s")
    
    print("=" * 50)


#  ====================== Lancer le programme pour tester le code  =====================


"""
grille = generer_puzzle(5, 80, seed=11)
n = len(grille)
# Résout le puzzle une 1ère fois, avec chronomètre affiché en direct

chemin,NOEUDS = taquin_nxn(grille,afficher_progression=True)
# Affiche chaque état de la résolution, étape par étape
nb_mouvements = 0
for etat in chemin:  
    print("=" * 20)
    print(f"Mouvement {nb_mouvements}")
    print("=" * 20)
    afficher_taquin(etat, n)
    nb_mouvements += 1

print(f"Le nombre de coups necessaire pour resoudre le puzzle est de {nb_mouvements-1}")                        # nombre total d'étapes de la solution
print(f"Temps écoulé: {time.process_time()} Secondes")    # temps CPU total écoulé
print(f"Le nombre de noeuds explorés est: {NOEUDS} noeuds")
print("\nTerminé") """




#  ======================== Rapport de Benchmark  ====================================


# ====================== Taquin 3x3  ===========================

configs_3x3 = [
    {"label": "3x3 Très facile",      "n": 3, "nb_coups": 5,   "seed": 1},
    {"label": "3x3 Facile",           "n": 3, "nb_coups": 10,  "seed": 2},
    {"label": "3x3 Moyen",            "n": 3, "nb_coups": 20,  "seed": 3},
    {"label": "3x3 Intermédiaire",    "n": 3, "nb_coups": 40,  "seed": 4},
    {"label": "3x3 Difficile",        "n": 3, "nb_coups": 80,  "seed": 5},
    {"label": "3x3 Très difficile",   "n": 3, "nb_coups": 150, "seed": 6},
]

#  ============================ Taquin 4x4  ==============================

configs_4x4 = [
    {"label": "4x4 Très facile",      "n": 4, "nb_coups": 5,   "seed": 1},
    {"label": "4x4 Facile",           "n": 4, "nb_coups": 10,   "seed": 2},
    {"label": "4x4 Moyen",            "n": 4, "nb_coups": 20,   "seed": 3},
    {"label": "4x4 Intermédiaire",    "n": 4, "nb_coups": 40,  "seed": 4},
    {"label": "4x4 Difficile",        "n": 4, "nb_coups": 60,  "seed": 5},
    {"label": "4x4 tDifficile",        "n": 4, "nb_coups": 80,  "seed": 5},
]

configs_5x5 = [
    {"label": "5x5 Très facile",      "n": 5, "nb_coups": 10,   "seed": 7},
    {"label": "5x5 Facile",           "n": 5, "nb_coups": 20,   "seed": 8},
    {"label": "5x5 Intermédiaire",    "n": 5, "nb_coups": 50,  "seed": 10},
    {"label": "5x5 Difficile",        "n": 5, "nb_coups": 70,  "seed": 11},
    {"label": "5x5 Très difficile",   "n": 5, "nb_coups": 75,  "seed": 12},
    ]

configs_7x7= [
    {"label": "7x7 Très facile",      "n": 7, "nb_coups": 50,    "seed": 13},
    {"label": "7x7 Facile",           "n": 7, "nb_coups": 100,   "seed": 14},
    {"label": "7x7 Intermédiaire",    "n": 7, "nb_coups": 500,   "seed": 16},
    {"label": "7x7 Difficile",        "n": 7, "nb_coups": 1000,  "seed": 17},
    {"label": "7x7 Très difficile",   "n": 7, "nb_coups": 2000,  "seed": 18},
]

resultats = benchmark(configs_5x5)
stats = calculer_statistiques(resultats)
afficher_statistiques(stats)

