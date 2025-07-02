
import math
import matplotlib.pyplot as plt
import numpy as np
from abc import ABC, abstractmethod

# Exception pour indiquer que le senior ne peut plus continuer la marche
class StopMarche(Exception):
    """
    Exception levée lorsque le senior ne peut plus continuer la marche
    (fatigue ou énergie épuisée).
    """
    pass

# Représente le parcours avec ses pentes et longueurs de segments
class Parcours:
    """
    Représente un parcours de marche avec des segments définis par leur pente et longueur.
    
    Attributes:
        pente_par_segment (dict): dictionnaire des pentes par segment.
        longueur_des_segments (dict): dictionnaire des longueurs en m par segment.
    """
    
    def __init__(self, pente_par_segment, longueur_des_segments):
        self.pente_par_segment = pente_par_segment
        self.longueur_des_segments = longueur_des_segments

    # Affiche un graphique du parcours selon les pentes
    def construire_parcours(self):
        """
        Construit une visualisation du profil du parcours basé sur les segments définis.
        """
        x_positions = [0]
        y_positions = [1000]

        for i in range(1, len(self.pente_par_segment) + 1):
            angle = self.pente_par_segment[i]
            length = self.longueur_des_segments[i]
            dx = length * math.cos(angle)
            dy = length * math.sin(angle)
            x_positions.append(x_positions[-1] + dx)
            y_positions.append(y_positions[-1] + dy)

        plt.figure(figsize=(8, 4))
        plt.plot(x_positions, y_positions, marker='o', linestyle='-', color='blue')
        plt.title("Profil du parcours")
        plt.xlabel("Distance horizontale cumulée (m)")
        plt.ylabel("Altitude (m)")
        plt.grid(True)
        plt.axis('equal')
        plt.show()

    # Calcule le nombre total de pas sur le parcours en fonction des longeurs de pas du senior
    def calcul_index_max_D(self, longueur_des_pas_segment):
        """
        Calcule le nombre total de pas et le nombre de pas par segment.

        Args:
            longueur_des_pas_segment (dict): longueur des pas du senior pour chaque segment.

        Returns:
            tuple: (total des pas, dictionnaire des pas par segment).
        """
        nbre_de_pas = {}
        for seg_id in self.longueur_des_segments:
            long_segment = self.longueur_des_segments[seg_id]
            long_pas = longueur_des_pas_segment[seg_id]
            nbre_de_pas[seg_id] = int(long_segment / long_pas)
        return sum(nbre_de_pas.values()), nbre_de_pas

    # Construit la liste des valeurs pas à pas (ex: pente ou longueur de pas)
    def construire_par_pas(self, dict_valeurs, nombre_pas_par_morceau):
        """
        Étend une valeur constante sur tous les pas d'un segment.

        Args:
            dict_valeurs (dict): valeur par segment.
            nombre_pas_par_morceau (dict): nombre de pas par segment.

        Returns:
            list: liste étendue des valeurs par pas.
        """
        valeurs = []
        for seg_id in dict_valeurs:
            valeurs += [dict_valeurs[seg_id]] * nombre_pas_par_morceau[seg_id]
        return valeurs

# Représente un senior avec ses caractéristiques physiques
class Seniors:
    """
    Représente les caractéristiques physiques d'un senior marcheur.

    Attributes:
        age (int): âge du senior.
        mass (float): masse corporelle.
        longueur_des_pas (float): longueur de pas du senior.
        stock_energy_initial (float): énergie initiale disponible.
        maximal_power (float): puissance maximale que peut fournir le senior.
    """
    def __init__(self, age, mass, longueur_des_pas, stock_energy_initial, maximal_power):
        self.age = age
        self.mass = mass
        self.longueur_des_pas = longueur_des_pas
        self.stock_energy_initial = stock_energy_initial
        self.maximal_power = maximal_power

# Gère la dynamique de fatigue (transition entre états de fatigue)
class Fatigue:
    """
    Gère la dynamique de transition des états de fatigue d’un individu.

    Attributes:
        mu_recuperation (list): taux de récupération par niveau.
        k_fatigue (list): taux d'aggravation de la fatigue.
        n_etats (int): nombre d'états de fatigue.
    """
    def __init__(self, mu_recuperation, k_fatigue, n_etats=5):
        self.n_etats = n_etats
        self.mu_recuperation = mu_recuperation
        self.k_fatigue = k_fatigue

    def transition_etat(self, etat_actuel, intensite, facteur, direction):
        """
        Calcule une transition stochastique entre états de fatigue.

        Args:
            etat_actuel (int): niveau actuel de fatigue.
            intensite (float): intensité de l'effort (energie depensee) ou de la récupération.
            facteur (list): liste des facteurs par niveau.
            direction (int): 1 pour fatigue, -1 pour récupération.

        Returns:
            int: nouvel état de fatigue.
        """
        n = self.n_etats
        distribution = np.zeros(n)
        p_transition = 1 - np.exp(-intensite * facteur[etat_actuel])
        p_stay = 1 - p_transition
        if 0 < etat_actuel < n-1:
            distribution[etat_actuel] = abs(p_stay)
            distribution[etat_actuel + direction] = abs(p_transition)
        elif etat_actuel == 0:
            distribution[etat_actuel] = abs(p_stay)
            distribution[etat_actuel + 1] = abs(p_transition)
        elif etat_actuel == n-1:
            distribution[etat_actuel] = abs(p_stay)
            distribution[etat_actuel - 1] = abs(p_transition)
        return np.random.choice(n, p=distribution)

    def mise_a_jour_fatigue_en_mouvement(self, etat_actuel, energie_depensee):
        """
        Met à jour l'état de fatigue en mouvement.

        Args:
            etat_actuel (int): niveau actuel de fatigue.
            energie_depensee (float): énergie utilisée pour le pas.

        Returns:
            int: nouvel état de fatigue.
        """
        return self.transition_etat(etat_actuel, intensite=energie_depensee, facteur=self.k_fatigue, direction=1)

    def mise_a_jour_fatigue_au_repos(self, etat_actuel, recuperation):
        """
        Met à jour l'état de fatigue au repos.

        Args:
            etat_actuel (int): niveau actuel de fatigue.
            recuperation (float): niveau d'effet récupérateur.

        Returns:
            int: nouvel état de fatigue.
        """
        return self.transition_etat(etat_actuel, intensite=recuperation, facteur=self.mu_recuperation, direction=-1)

# Interface pour les stratégies de récupération
class StrategieRecuperation(ABC):
    """
    Interface abstraite pour les stratégies de récupération.
    """
    @abstractmethod
    def doit_se_reposer(self, etat_fatigue):
        pass

    @abstractmethod
    def appliquer_pause(self, etat_fatigue):
        pass

# Stratégie fixe : pause de durée fixe dès qu’un seuil est dépassé
class StrategieRecuperationFixe(StrategieRecuperation):
    """
    Stratégie de récupération avec seuil de fatigue et durée de repos fixe.

    Args:
        seuil (int): niveau de fatigue déclenchant la pause.
        duree_pause (int): nombre de pas de repos.
        fatigue_model (Fatigue): instance de modèle de fatigue.
    """
    def __init__(self, seuil, duree_pause, fatigue_model):
        self.seuil = seuil
        self.duree_pause = duree_pause
        self.fatigue_model = fatigue_model
        self.pas_restants_en_pause = 0

    def doit_se_reposer(self, etat_fatigue):
        return etat_fatigue >= self.seuil and self.pas_restants_en_pause == 0

    def appliquer_pause(self, etat_fatigue):
        self.pas_restants_en_pause = self.duree_pause

    def mise_a_jour_pause(self, etat):
        etat.etat_fatigue = self.fatigue_model.mise_a_jour_fatigue_au_repos(etat.etat_fatigue, recuperation=6.0)
        etat.vitesse_actuelle = 0
        self.pas_restants_en_pause -= 1
        if self.pas_restants_en_pause <= 0:
            etat.en_pause = False

# Stratégie avec seuil d'entrée et seuil de sortie pour sortir de la pause
class StrategieRecuperationSeuilDouble(StrategieRecuperation):
    """
    Stratégie où un senior se repose au-delà d'un seuil d'entrée
    et reprend sa marche dès qu'il descend sous un seuil de sortie.
    """
    def __init__(self, seuil_entree, seuil_sortie, fatigue_model):
        self.seuil_entree = seuil_entree
        self.seuil_sortie = seuil_sortie
        self.fatigue_model = fatigue_model
        self.en_recup = False

    def doit_se_reposer(self, etat_fatigue):
        if not self.en_recup and etat_fatigue >= self.seuil_entree:
            self.en_recup = True
            return True
        elif self.en_recup and etat_fatigue <= self.seuil_sortie:
            self.en_recup = False
            return False
        return self.en_recup

    def appliquer_pause(self, etat_fatigue):
        # Pas besoin de planifier une durée
        pass

    def mise_a_jour_pause(self, etat):
        etat.etat_fatigue = self.fatigue_model.mise_a_jour_fatigue_au_repos(
            etat.etat_fatigue, recuperation=6.0
        )
        etat.vitesse_actuelle = 0
        if etat.etat_fatigue <= self.seuil_sortie:
            etat.en_pause = False

# Stratégie immédiate : le senior entre en pause dès qu'il dépasse un seuil, et sort dès qu’il est redescendu
class StrategieRecuperationImmediate(StrategieRecuperation):
    """
    Stratégie de récupération immédiate : entrée dès qu'un seuil est atteint,
    sortie dès qu'il est redescendu.
    """
    def __init__(self, seuil_entree, fatigue_model):
        self.seuil_entree = seuil_entree
        self.fatigue_model = fatigue_model
        self.en_recup = False

    def doit_se_reposer(self, etat_fatigue):
        if not self.en_recup and etat_fatigue >= self.seuil_entree:
            self.en_recup = True
            return True
        elif self.en_recup and etat_fatigue < self.seuil_entree:
            self.en_recup = False
            return False
        return self.en_recup

    def appliquer_pause(self, etat_fatigue):
        pass

# Interface pour les stratégies de durée de pas
class StrategyDureeDesPas(ABC):
    @abstractmethod
    def get_duree(self, index_du_pas):
        pass

# Stratégie de durée constante pour les pas
class StrategieConstante(StrategyDureeDesPas):
    def __init__(self, durees_par_morceau, nombre_pas_par_morceau):
        self.durees = []
        for seg_id in durees_par_morceau:
            self.durees += [durees_par_morceau[seg_id]] * nombre_pas_par_morceau[seg_id]

    def get_duree(self, i):
        return self.durees[i]

# État courant du senior
class Etat:
    def __init__(self):
        self.stock_energie = None
        self.vitesse_actuelle = 0
        self.etat_fatigue = 0
        self.index_pas = 0
        self.en_pause = False

# Classe principale qui exécute la simulation de marche
class Simulation:
    def __init__(self, strategie_duree, strategie_recuperation, fatigue_model, senior, pentes):
        self.strategie_duree = strategie_duree
        self.strategie_recuperation = strategie_recuperation
        self.fatigue_model = fatigue_model
        self.senior = senior
        self.pentes = pentes

    def step(self, etat, longueur_pas, i, coeff_fatigue):
        if etat.stock_energie is None:
            etat.stock_energie = self.senior.stock_energy_initial

        if etat.en_pause:
            self.strategie_recuperation.mise_a_jour_pause(etat)
            print(f"Pas {i+1}: Repos - Énergie: {etat.stock_energie:.2f}, Fatigue: {etat.etat_fatigue}")
            return etat, 0

        if self.strategie_recuperation.doit_se_reposer(etat.etat_fatigue):
            etat.en_pause = True
            self.strategie_recuperation.appliquer_pause(etat.etat_fatigue)
            print(f"Pas {i+1}: Début de pause - Énergie: {etat.stock_energie:.2f}, Fatigue: {etat.etat_fatigue}")
            return self.step(etat, longueur_pas, i, coeff_fatigue)

        pente = self.pentes[i]
        duree = self.strategie_duree.get_duree(i)
        vitesse = (longueur_pas / duree) * coeff_fatigue[etat.etat_fatigue]
        etat.vitesse_actuelle = vitesse

        energie_cinetique = self.calculer_energie_cinetique_du_pas(vitesse)
        energie_gravitationnelle = self.calculer_energie_gravitationnelle_du_pas(pente, longueur_pas)
        energie_depensee = self.calculer_energie_depensee_du_pas(pente, energie_cinetique, energie_gravitationnelle)

        if energie_depensee < energie_gravitationnelle:
            raise StopMarche("Ne peux plus continuer")

        etat.stock_energie -= energie_depensee
        if etat.stock_energie <= 0:
            raise StopMarche("Énergie épuisée")

        etat.etat_fatigue = self.fatigue_model.mise_a_jour_fatigue_en_mouvement(etat.etat_fatigue, energie_depensee)
        etat.index_pas += 1

        return etat, energie_depensee

    def calculer_energie_cinetique_du_pas(self, vitesse):
        return 0.5 * self.senior.mass * vitesse ** 2

    def calculer_energie_gravitationnelle_du_pas(self, pente, longueur_pas):
        return self.senior.mass * longueur_pas * 9.81 * np.sin(pente)

    def calculer_energie_depensee_du_pas(self, pente, energie_cinetique_du_pas, energie_gravitationelle_du_pas):
        if energie_gravitationelle_du_pas >= 0:
            return energie_cinetique_du_pas + energie_gravitationelle_du_pas
        elif abs(energie_gravitationelle_du_pas) < energie_cinetique_du_pas:
            return energie_cinetique_du_pas - abs(energie_gravitationelle_du_pas)
        else:
            return abs(energie_gravitationelle_du_pas) - energie_cinetique_du_pas

# Exemple de simulation de deux seniors avec des stratégies différentes
if __name__ == "__main__":
    # Construction du parcours
    parcours = Parcours({1: 0.1, 2: 0, 3: -0.1, 4: 0.2}, {1: 1000, 2: 1000, 3: 600, 4: 700})
    parcours.construire_parcours()
    _, nbre_de_pas = parcours.calcul_index_max_D({1: 0.6, 2: 0.65, 3: 0.55, 4: 0.5})
    long_pas = parcours.construire_par_pas({1: 0.6, 2: 0.65, 3: 0.55, 4: 0.5}, nbre_de_pas)
    pentes = parcours.construire_par_pas(parcours.pente_par_segment, nbre_de_pas)

    # Coefficients selon niveau de fatigue
    coeff_fatigue = [1.0, 0.70, 0.50, 0.4, 0.2]

    # Modèle de fatigue partagé
    fatigue = Fatigue([0.9, 0.8, 0.7, 0.6, 0.5], [0.8, 1.0, 1.2, 1.4, 1.6])
    duree = StrategieConstante({1: 1.4, 2: 1.3, 3: 1.5, 4: 1.6}, nbre_de_pas)

    # Premier senior avec stratégie fixe
    senior1 = Seniors(80, 68, long_pas, 100000, 5500)
    recup1 = StrategieRecuperationFixe(2, 5, fatigue)
    simulation1 = Simulation(duree, recup1, fatigue, senior1, pentes)

    # Second senior avec stratégie à seuils doubles
    senior2 = Seniors(77, 70, long_pas, 100000, 5500)
    recup2 = StrategieRecuperationSeuilDouble(4, 1, fatigue)
    simulation2 = Simulation(duree, recup2, fatigue, senior2, pentes)

    # Lancement de la simulation
    print("\n=== Simulation Senior 1 (Récupération Fixe) ===")
    etat1 = Etat()
    try:
        for i, longueur_pas in enumerate(senior1.longueur_des_pas):
            etat1, _ = simulation2.step(etat1, longueur_pas, i, coeff_fatigue)
            if not etat1.en_pause:
                print(f"Epoch {i+1}: Énergie: {etat1.stock_energie:.2f}, Vitesse: {etat1.vitesse_actuelle:.2f}, Fatigue: {etat1.etat_fatigue}, Index: {etat1.index_pas}")
    except StopMarche as e:
        print(f"Senior 1 a dû s'arrêter : {e}") 

    print("\n=== Simulation Senior 2 (Récupération Seuil Double) ===")
    etat2 = Etat()
    try:
        for i, longueur_pas in enumerate(senior2.longueur_des_pas):
            etat2, _ = simulation2.step(etat2, longueur_pas, i, coeff_fatigue)
            if not etat2.en_pause:
                print(f"Epoch {i+1}: Énergie: {etat2.stock_energie:.2f}, Vitesse: {etat2.vitesse_actuelle:.2f}, Fatigue: {etat2.etat_fatigue}, Index: {etat2.index_pas}")
    except StopMarche as e:
        print(f"Senior 2 a dû s'arrêter : {e}")
