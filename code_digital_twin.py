
import math
import matplotlib.pyplot as plt
import numpy as np
from abc import ABC, abstractmethod
import matplotlib.animation as animation
import pandas as pd

np.random.seed(10)
#print(random.random())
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

        return y_positions

    # Calcule le nombre total de pas sur le parcours en fonction des longeurs de pas du senior
    def calcul_index_max_D(self, longueur_des_pas_segment):
        """
        Calcule le nombre total de pas et le nombre de pas par segment.
        La longueur des oas est définie en fonction des pentes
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
    
    def plot_parcours(self,pente_des_pas, longueur_des_pas,D_max, altitude=[1000]):
        """
        Permet de définir le parcours; utile pour le plot du parcours.

        Args:
            longueur_des_pas(liste) : tableau de longueur en mètre de chaque pas
            pente_des_pas (liste): tableau des pentes à chaque pas.
            D_max (int): Le nombre maximal de pas.

        Returns :
            altitude (liste) : tableau de l'altitude à chaque pas
            
        """

        for index in range(1, D_max+1):
            
            #altitude.append(altitude[index-1]+ longueur_des_pas[index-1]*pente_des_pas[index-1]*0.01*180/math.pi)
            delta_altitude = longueur_des_pas[index-1]*pente_des_pas[index-1]*0.01*180/math.pi
            altitude.append(altitude[-1] + delta_altitude)

        return altitude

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
        
    """
    def __init__(self, n_etats=5):
        self.n_etats = n_etats

    def get_proba_fatigue(self,etat_actuel, intensite):
        
        """
        Donne la proba de transition vers un état plus fatigué en fonction
        de l’état actuel et de l’énergie dépensée (intensité).
        """
        segments_all = {
            0: [(0, 26, 0.0012), (26, 35, 0.0013), (35, 57, 0.0016), (57, 86, 0.0024)],
            1: [(0, 26, 0.002), (26, 35, 0.0021), (35, 57, 0.0023), (57, 86, 0.00375)],
            2: [(0, 26, 0.003), (26, 35, 0.00315), (35, 57, 0.00333), (57, 86, 0.00545)],
            3: [(0, 26, 0.004), (26, 35, 0.0042), (35, 57, 0.00462), (57, 86, 0.0075)],
        }

        segments = segments_all.get(etat_actuel, [])
        for (x_min, x_max, p) in segments:
            if x_min <= intensite < x_max:
                return p
        return segments[-1][2] if segments else 0.0  

    def get_proba_au_repos(self, p=0.015):
        return p

    def transition_etat(self, etat_actuel, direction, intensite=None):
        
        """
        Calcule une transition stochastique entre états de fatigue ou récupération.
        """
        n = self.n_etats
        distribution = np.zeros(n)

        if direction == 1:
            
            if etat_actuel > n - 1:
                return etat_actuel  
            p_transition = self.get_proba_fatigue(etat_actuel, intensite)
            p_stay = 1 - p_transition

            distribution[etat_actuel] = p_stay
            distribution[etat_actuel + 1] = p_transition
            
            #print(p_transition)

        elif direction == -1:
            #  Repos : proba constante
            p_recup = self.get_proba_au_repos(p=0.015)  
            if etat_actuel == 0:
                return 0
            distribution[etat_actuel] = 1 - p_recup
            distribution[etat_actuel - 1] = p_recup

        else:
            raise ValueError("Direction doit être 1 (mouvement) ou -1 (repos).")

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
        return self.transition_etat(etat_actuel, intensite=energie_depensee, direction=1)

    def mise_a_jour_fatigue_au_repos(self, etat_actuel):
        """
        Met à jour l'état de fatigue au repos.

        Args:
            etat_actuel (int): niveau actuel de fatigue.
            recuperation (float): niveau d'effet récupérateur.

        Returns:
            int: nouvel état de fatigue.
        """
        return self.transition_etat(etat_actuel, direction=-1)

# Classe Parent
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
        fatigue_model (Fatigue): instance de la classe de fatigue.
        
    """
    def __init__(self, seuil, duree_pause, fatigue_model):
        self.seuil = seuil
        self.duree_pause = duree_pause
        self.fatigue_model = fatigue_model
        self.pas_restants_en_pause = 0
        #self.t_repos = 0


    def doit_se_reposer(self, etat_fatigue):
        """_summary_
                Elle détermine si l’individu doit entrer en pause à un moment donné.
                etat_fatigue >= self.seuil : le niveau de fatigue dépasse le seuil critique.

                self.pas_restants_en_pause == 0 : l'individu n’est pas déjà en pause (sinon on ne relance pas une nouvelle pause).

        Args:
            etat_fatigue (int): Decrit l'etat de fatigue actuel de la personne

        Returns:
            _type_: _description_
            Un booléen :

            True si la personne est suffisamment fatiguée et qu’elle n’est pas déjà en train de se reposer.

            False sinon.
        """
        return etat_fatigue >= self.seuil and self.pas_restants_en_pause == 0

    def appliquer_pause(self, etat_fatigue):
        self.pas_restants_en_pause = self.duree_pause

    def mise_a_jour_pause(self, etat):
        etat.etat_fatigue = self.fatigue_model.mise_a_jour_fatigue_au_repos(
            etat.etat_fatigue
        )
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
    def __init__(self, seuil_entree, seuil_sortie, fatigue_model ):
        self.seuil_entree = seuil_entree
        self.seuil_sortie = seuil_sortie
        self.fatigue_model = fatigue_model
        self.t_repos = 0
        self.en_recup = False
        

    def doit_se_reposer(self, etat_fatigue):
        if not self.en_recup and etat_fatigue >= self.seuil_entree:
            self.en_recup = True
            self.t_repos = 0
            return True
        elif self.en_recup and etat_fatigue <= self.seuil_sortie:
            self.en_recup = False
            return False
        return self.en_recup

    def appliquer_pause(self, etat_fatigue):
        # Pas besoin de planifier une durée
        pass

    def mise_a_jour_pause(self, etat):
        self.t_repos += 1
        etat.etat_fatigue = self.fatigue_model.mise_a_jour_fatigue_au_repos(
            etat.etat_fatigue,
            t_repos=self.t_repos
        )
        etat.vitesse_actuelle = 0
        if etat.etat_fatigue <= self.seuil_sortie:
            etat.en_pause = False

class StrategieRecuperationImmediate(StrategieRecuperation):
    def __init__(self, seuil_entree, fatigue_model):
        self.seuil_entree = seuil_entree
        self.fatigue_model = fatigue_model
        self.en_recup = False
        self.t_repos = 0


    def doit_se_reposer(self, etat_fatigue):
        if not self.en_recup and etat_fatigue >= self.seuil_entree:
            self.en_recup = True
            self.t_repos = 0
            return True
        elif self.en_recup and etat_fatigue < self.seuil_entree:
            self.en_recup = False
            return False
        return self.en_recup

    def appliquer_pause(self, etat_fatigue):
        pass

    def mise_a_jour_pause(self, etat):
        self.t_repos += 1
        etat.etat_fatigue = self.fatigue_model.mise_a_jour_fatigue_au_repos(
            etat.etat_fatigue,
            t_repos=self.t_repos
        )
        etat.vitesse_actuelle = 0
        if etat.etat_fatigue < self.seuil_entree:
            etat.en_pause = False


# Stratégie immédiate : le senior entre en pause dès qu'il dépasse un seuil, et sort dès qu’il est redescendu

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

        # Choix action pause ou marche
        if etat.en_pause == False and self.strategie_recuperation.doit_se_reposer(etat.etat_fatigue):
            # parametrage de pause
            etat.en_pause = True
            self.strategie_recuperation.appliquer_pause(etat.etat_fatigue)
            #print(f"Epoch {i+1}: Début de pause - Énergie: {etat.stock_energie:.2f}, Fatigue: {etat.etat_fatigue}, Index: {etat.index_pas}")
            return self.step(etat, longueur_pas, i, coeff_fatigue) # Rappelle immédiatement step en mode pause
        
        # applique la pause
        if etat.en_pause:
            p_transition=self.fatigue_model.get_proba_au_repos()
            self.strategie_recuperation.mise_a_jour_pause(etat) 
            #print(f"Epoch {i+1}: Repos - Énergie: {etat.stock_energie:.2f}, Fatigue: {etat.etat_fatigue}, Index: {etat.index_pas}")
            return 0,0, etat, 0,0, p_transition,0,0
       

        # applique la marche calcul duree
        duree = self.strategie_duree.get_duree(i)

        # Correcteur d'action
        vitesse_non_corrigee=(longueur_pas / duree)
        vitesse = (longueur_pas / duree) * coeff_fatigue[etat.etat_fatigue]
        
        # calcul etat suivant
        etat.vitesse_actuelle = vitesse # virer

        pente = self.pentes[i]
        energie_cinetique = self.calculer_energie_cinetique_du_pas(vitesse)
        energie_cinetique_non_corrigee=self.calculer_energie_cinetique_du_pas(vitesse_non_corrigee)
        energie_gravitationnelle = self.calculer_energie_gravitationnelle_du_pas(pente, longueur_pas)
        energie_depensee = self.calculer_energie_depensee_du_pas(pente, energie_cinetique, energie_gravitationnelle)
        energie_depensee_non_corrigee=self.calculer_energie_depensee_du_pas(pente, energie_cinetique_non_corrigee, energie_gravitationnelle)
        if etat.stock_energie < energie_gravitationnelle: # A justifier
            raise StopMarche("Ne peux plus continuer")

        etat.stock_energie -= energie_depensee
        #print(energie_depensee  )
        if etat.stock_energie <= 0:
            raise StopMarche("Énergie épuisée")

        p_transition = self.fatigue_model.get_proba_fatigue(etat.etat_fatigue, energie_depensee)
        etat.etat_fatigue = self.fatigue_model.mise_a_jour_fatigue_en_mouvement(etat.etat_fatigue, energie_depensee)
        etat.index_pas += 1

        return vitesse,vitesse_non_corrigee, etat, energie_depensee,energie_depensee_non_corrigee,p_transition,energie_cinetique,energie_gravitationnelle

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





#----------------------------------------------------Plot------------------------------------------------------------------



def animer_evolution_donnees(D_max, E_restant, energie_depensee, vitesse_corrected, etat_evolution_fatigue,altitude_parcours,repos_mask):
    # Création des sous-graphes (sans altitude)
    fig, (ax1, ax2, ax4, ax5,ax6) = plt.subplots(5, 1, figsize=(10, 8), sharex=True)
    fig.suptitle("Évolution synchronisée des données")

    # Subplot 1 : Altitude
    ax1.set_xlim(0, D_max+200)
    ax1.set_ylim(min(altitude_parcours), max(altitude_parcours) + 10)
    ax1.set_ylabel("Parcours réalisé")
    line6, = ax1.plot([], [], label='Altitude', color='orange')
    line_repos, = ax1.plot([], [], linestyle='--', color='red', label='Repos')


    ax1.legend()

    # Subplot 1 : Énergie restante
    #ax6.set_xlim(0, D_max+200)
    #ax6.set_ylim(0, max(E_restant) + 10)
    ax6.set_xticks(range(0, D_max + 200, 100))
    ax6.set_yticks(range(0, int(max(E_restant)) + 10, 10000))
    ax6.set_ylabel("Énergie restante (J)")
    ax6.tick_params(axis='x', labelsize=8)
    line1, = ax6.plot([], [], label='Énergie restante', color='green')
    ax6.legend()

    # Subplot 2 : Énergie dépensée
    ax2.set_xlim(0, D_max)
    ax2.set_ylim(0, max(energie_depensee) + 100)
    ax2.set_ylabel("Énergie dépensée (J)")
    line2, = ax2.plot([], [], label='Énergie dépensée', color='red')
    ax2.legend()

    # Subplot 3 : Vitesse
    #ax3.set_xlim(0, simulation.D_max)
    #ax3.set_ylim(0, max(vitesse) + 1)
    #ax3.set_xlabel("Pas")
    # ax3.set_ylabel("Vitesse (m/s)")
    #line3, = ax3.plot([], [], label='Vitesse', color='blue')
    #ax3.legend()

    # Subplot 4 : Vitesse corrigée (fatigue)
    ax4.set_xlim(0, D_max+200)
    ax4.set_ylim(0, max(vitesse_corrected) + 1)
    ax4.set_xlabel("Index d")
    ax4.set_ylabel("Vitesse corrigée (m/s)")
    line4, = ax4.plot([], [], label='Vitesse corrigée', color='pink')
    ax4.legend()

    # Subplot 5 : Évolution fatigue
    ax5.set_xlim(0,D_max+200)
    ax5.set_ylim(0, 4)
    ax5.set_xlabel("Index d")
    ax5.set_ylabel("Évolution fatigue")
    line5, = ax5.plot([], [], color='navy')

    # Données animées
    xdata, y1, y2, y4, y5, y6 = [], [], [], [], [],[]

    # Fonction d'initialisation
    def init():
        for line in (line1, line2, line4, line5, line6):
            line.set_data([], [])
        return line1, line2,  line4, line5, line6

    def update(frame):

    # Sécurité : ne pas aller au-delà de la taille des données
        if frame >= len(altitude_parcours) or frame >= len(repos_mask):
            return line1, line2, line4, line5, line6, line_repos

        xdata.append(frame)
        y1.append(E_restant[frame])
        y2.append(energie_depensee[frame])
        y4.append(vitesse_corrected[frame])
        y5.append(etat_evolution_fatigue[frame])
        y6.append(altitude_parcours[frame])

        line1.set_data(xdata, y1)
        line2.set_data(xdata, y2)
        line4.set_data(xdata, y4)
        line5.set_data(xdata, y5)

        # Séparation des points altitude en fonction du repos
        x_altitude_marche = []
        y_altitude_marche = []
        x_altitude_repos = []
        y_altitude_repos = []

        for i in range(len(xdata)):
            if i < len(repos_mask) and repos_mask[i]:
                x_altitude_marche.append(None)
                y_altitude_marche.append(None)
                x_altitude_repos.append(xdata[i])
                y_altitude_repos.append(y6[i])
            else:
                x_altitude_marche.append(xdata[i])
                y_altitude_marche.append(y6[i])
                x_altitude_repos.append(None)
                y_altitude_repos.append(None)

        line6.set_data(x_altitude_marche, y_altitude_marche)  # orange (marche normale)
        line_repos.set_data(x_altitude_repos, y_altitude_repos)  # rouge pointillé (repos)

        return line1, line2, line4, line5, line6, line_repos




    # Lancement de l'animation
    ani = animation.FuncAnimation(
        fig, update, frames=len(E_restant),
        init_func=init, blit=True, interval=2, repeat=False
    )

    plt.tight_layout(rect=(0.0, 0.03, 1.0, 0.95))
    plt.grid(True)
    plt.show()
#------------------------------------------------------Plot-------------------------------------------------------------------



def run_simulation_once():
    
        # Construction du parcours
    parcours = Parcours({1:0, 2:-0.04712, 3:0.2356, 4:0.1571, 5:-0.1571, 6:0}, {1: 500, 2: 200, 3: 100, 4: 100,5:100,6:500})
    altitude_parcours=parcours.construire_parcours()
    nbre_total_de_pas, nbre_de_pas = parcours.calcul_index_max_D({1:0.6, 2:0.6, 3:0.45, 4:0.5, 5:0.5, 6:0.6})
    long_pas = parcours.construire_par_pas({1:0.6, 2:0.6, 3:0.45, 4:0.5, 5:0.5, 6:0.6}, nbre_de_pas)
    pentes = parcours.construire_par_pas(parcours.pente_par_segment, nbre_de_pas)


    # Coefficients selon niveau de fatigue
    coeff_fatigue = [1.0, 0.85, 0.65, 0.45, 0.2]

    # Modèle de fatigue 
    fatigue = Fatigue()
    duree = StrategieConstante({1:0.8, 2:1, 3:1.2, 4:0.9, 5:0.9, 6:0.8}, nbre_de_pas)

    # Premier senior avec stratégie fixe
    senior1 = Seniors(80, 68, long_pas, 100000, 5500)
    recup1 = StrategieRecuperationFixe(4, 50, fatigue)
    simulation1 = Simulation(duree, recup1, fatigue, senior1, pentes)

    # Second senior avec stratégie à seuils doubles
    #senior2 = Seniors(77, 70, long_pas, 100000, 5500)
    #recup2 = StrategieRecuperationSeuilDouble(4, 1, fatigue)
    #simulation2 = Simulation(duree, recup2, fatigue, senior2, pentes)

    # Lancement de la simulation
    print("\n=== Simulation Senior 1 (Récupération Fixe) ===")
    etat1 = Etat()
    
    #nbre_pas_avt_transition={0: [], 1 : [], 2:[], 3:[]}
    #etat_pred=etat1.etat_fatigue
    
    energie_depensee_liste=[]
    vitesse_de_marche=[]
    energie_restante_au_cours_de_la_marche=[]
    evolution_fatigue=[]
    proba=[]
    energie_cinetique_=[]
    energie_gravitationnelle_=[]
    vitesse_non_corrigee_=[]
    energie_depensee_non_corrigee_=[]
    repos_mask = []
 
    # Calculer pas du senior par le parcours sélectionner
    iteration_totale=0
    try:
        #print(len(senior1.longueur_des_pas))
        while etat1.index_pas < len(senior1.longueur_des_pas): # nbTotPas
            # Cette boucle tourne en fonction du nombre total de pas à effectuer.
            # Lorsqu'on entre dans une pause, la valeur d'index_pas reste constante tout au long de la pause.
            # Par exemple, tant que index_pas vaut 50, la condition (index_pas < 2621) sera vraie pendant toute la pause,
            # donc la boucle continue à s'exécuter sans incrémenter index_pas.
            # Ainsi, index_pas n'est pas incrémenté pendant la pause, sa valeur reste la même jusqu'à la fin de la pause.
            # En conséquence, si la personne doit faire 2621 pas mais qu'elle se repose pendant 100 itérations,
            # la boucle s'exécutera en tout 2721 fois (2621 pas + 100 itérations de pause).
            print(iteration_totale)
        #for i, longueur_pas in enumerate(senior1.longueur_des_pas):
            vitesse,vitesse_non_corrigee, etat, energie_depensee,energie_depensee_non_corrigee,p_transition,energie_cinetique,energie_gravitationnelle = simulation1.step(etat1,senior1.longueur_des_pas[etat1.index_pas], etat1.index_pas , coeff_fatigue)
            #print(f'energie dépensée is : {energie_depense}')
            
            #etat_fatigue_actuel = etat1.etat_fatigue
            #if etat_fatigue_actuel != etat_pred:
                #if etat_pred in nbre_pas_avt_transition:
                    #nbre_pas_avt_transition[etat_pred].append(i)
                #etat_pred = etat_fatigue_actuel
            
            #enregistrement
            energie_depensee_liste.append(energie_depensee)
            energie_depensee_non_corrigee_.append(energie_depensee_non_corrigee)
            vitesse_de_marche.append(vitesse)
            vitesse_non_corrigee_.append(vitesse_non_corrigee)
            energie_restante_au_cours_de_la_marche.append(etat1.stock_energie)
            evolution_fatigue.append(etat1.etat_fatigue)
            proba.append(p_transition)
            energie_cinetique_.append(energie_cinetique)
            energie_gravitationnelle_.append(energie_gravitationnelle)
            repos_mask.append(etat1.en_pause)
            if not etat1.en_pause:
                pass
                #print(f"Epoch {i+1}: Énergie: {etat1.stock_energie:.2f}, Vitesse: {etat1.vitesse_actuelle:.2f}, Fatigue: {etat1.etat_fatigue}, Index: {etat1.index_pas}")
    except StopMarche as e:
        print(f"Senior 1 a dû s'arrêter : {e}")


    df = pd.DataFrame({
        "Énergie dépensée": energie_depensee_liste,
        "Energie depensee sans fatigue" : energie_depensee_non_corrigee_,
        "Vitesse": vitesse_de_marche,
        "vitesse non corrigee":vitesse_non_corrigee_,
        
        "Énergie restante": energie_restante_au_cours_de_la_marche,
        "Fatigue": evolution_fatigue,
        "Proba transition/récupération": proba,
        "Enegrice cinetique" : energie_cinetique_,
        "Energie gravitationnelle" : energie_gravitationnelle_
    })

    
    df.to_excel("mes_donnees.xlsx", index=False)

    plot_altitude_parcours=parcours.plot_parcours(pente_des_pas=pentes, longueur_des_pas=long_pas,D_max=nbre_total_de_pas, altitude=[1000])
    
    animer_evolution_donnees(D_max=nbre_total_de_pas, E_restant=energie_restante_au_cours_de_la_marche, energie_depensee=energie_depensee_liste, vitesse_corrected=vitesse_de_marche, etat_evolution_fatigue=evolution_fatigue, altitude_parcours=plot_altitude_parcours,repos_mask=repos_mask)
    
    #return nbre_pas_avt_transition

import matplotlib.pyplot as plt

if __name__ == "__main__":
    n_replicates = 1
    
    for rep in range(n_replicates):
        print(f"--- Réplication {rep+1} ---")
        transitions = run_simulation_once()



        
