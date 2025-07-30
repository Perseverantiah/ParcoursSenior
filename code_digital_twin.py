
import math
import matplotlib.pyplot as plt
import numpy as np
from abc import ABC, abstractmethod
import matplotlib.animation as animation
import pandas as pd

#np.random.seed(385)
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
    
    def __init__(self, pentes_en_pourcent, longueur_des_segments):
        self.pentes_en_pourcent = pentes_en_pourcent
        self.longueur_des_segments = longueur_des_segments
    def pourcentages_en_rad(self,pentes_en_pourcent): #pentes en pourcentage
        #pente_en_pourcent est de type dict

        pentes_en_rad=[]
        for val in pentes_en_pourcent.values():
            x=val/100
            angle = np.arctan(x)
            pentes_en_rad.append(angle)
        return pentes_en_rad
    
    def calculer_longueur_des_pas_par_segment(self, pentes_en_pourcent):
        """
        Calcule la longueur des pas pour chaque segment en fonction de la pente.
        Les longueurs sont définies empiriquement selon la difficulté de la montée/descente.

        :param pentes_en_pourcent: dict contenant les pentes (en %) pour chaque segment
        :return: liste des longueurs de pas correspondantes
        """

        longueurs_des_pas_par_segment = []

        for val in pentes_en_pourcent.values():
            # Plat
            if val == 0:
                longueurs_des_pas_par_segment.append(0.6)

            # Montée
            elif 0 < val <= 5:
                longueurs_des_pas_par_segment.append(0.55)
            elif 6 <= val <= 16:
                longueurs_des_pas_par_segment.append(0.5)
            elif 17 <= val <= 24:
                longueurs_des_pas_par_segment.append(0.45)
            elif val > 25:
                longueurs_des_pas_par_segment.append(0.35)

            # Descente
            elif val < -16:
                longueurs_des_pas_par_segment.append(0.45)
            elif -16 <= val <= -7:
                longueurs_des_pas_par_segment.append(0.5)
            elif -6 <= val <= -4:
                longueurs_des_pas_par_segment.append(0.55)
            elif -3 <= val < 0:
                longueurs_des_pas_par_segment.append(0.6)

            else:
                # Cas non couvert explicitement
                longueurs_des_pas_par_segment.append(0.5)  # valeur par défaut, à adapter si besoin

        return longueurs_des_pas_par_segment

            



    # Affiche un graphique du parcours selon les pentes
    def construire_parcours(self,pentes_en_rad):
        """
        Construit une visualisation du profil du parcours basé sur les segments définis.
        """
        x_positions = [0]
        y_positions = [1000]

        for i in range( len(pentes_en_rad)):
            angle = pentes_en_rad[i]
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
        La longueur des pas est définie en fonction des pentes
        Args:
            longueur_des_pas_segment (dict): longueur des pas du senior pour chaque segment.

        Returns:
            tuple: (total des pas, dictionnaire des pas par segment).
        """
        nbre_de_pas = {}

        for seg_id in range(len(self.longueur_des_segments)):
            long_segment = self.longueur_des_segments[seg_id]
            long_pas = longueur_des_pas_segment[seg_id]
            nbre_de_pas[seg_id] = int(long_segment / long_pas)

        return sum(nbre_de_pas.values()), nbre_de_pas

    # Construit la liste des valeurs pas à pas (ex: pente ou longueur de pas)
    def construire_par_pas(self, liste_valeurs, liste_nombre_pas):
        """
        Construit une liste pas à pas à partir :
        - d'une liste de valeurs par segment (liste_valeurs)
        - d'une liste du nombre de pas par segment (liste_nombre_pas)
        """
        valeurs = []
        for seg_id in range(len(liste_valeurs)):
            nb_pas = int(liste_nombre_pas[seg_id])
            valeurs.extend([liste_valeurs[seg_id]] * nb_pas)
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
        stock_energy_initial (float): énergie initiale disponible.
        maximal_power (float): puissance maximale que peut fournir le senior.
    """
    def __init__(self, age, mass, stock_energy_initial, maximal_power):
        self.age = age
        self.mass = mass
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


    def get_proba_au_repos(self,etat_actuel):
        
        """
        Donne la proba de transition vers un état plus fatigué en fonction
        de l’état actuel et de l’énergie dépensée (intensité).
        """
        segments_all = {
            
            0:0,
            1: 0.2,
            2: 0.2,
            3: 0.2,
            4: 0.2,
        }

        proba_moins_fatigue=segments_all[etat_actuel]
        
        return proba_moins_fatigue

    def transition_etat(self, etat_actuel, direction, intensite=None):
        """
        Calcule une transition stochastique entre états de fatigue ou récupération.
        """
        n = self.n_etats
        #distribution = np.zeros(n)

        if direction == 1:  # Transition vers un état plus fatigué
            if etat_actuel >= n - 1:  # Si on est au dernier état, on ne peut pas transiter plus haut
                return etat_actuel  

            p_transition = self.get_proba_fatigue(etat_actuel, intensite)
            #p_stay = 1 - p_transition

            
            u = np.random.uniform(0, 1)
            if u < p_transition:
                print(f'plus {u}')
                return etat_actuel + 1
            else:
                return etat_actuel

        elif direction == -1:  # Repos : transition vers un état moins fatigué
            p_recup = self.get_proba_au_repos(etat_actuel)
            if etat_actuel == 0:  # Si on est au premier état, on ne peut pas transiter plus bas
                return 0

            
            u = np.random.uniform(0, 1)
            if u < p_recup:
                print(f'moins {u}')
                return etat_actuel - 1
            else:
                return etat_actuel

        else:
            raise ValueError("Direction doit être 1 (mouvement) ou -1 (repos).")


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
    def parametrer_pause(self, etat_fatigue):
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

    def parametrer_pause(self, etat_fatigue):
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

    def parametrer_pause(self, etat_fatigue):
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

    def parametrer_pause(self, etat_fatigue):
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
    def calcul_duree(self, etat,senior):
        pass
class StrategieConstante(StrategyDureeDesPas):
    def __init__(self,coef_fatigue,durees_par_morceau=None,nombre_pas_par_morceau=None):
        #self.senior=senior
        self.coef_fatigue=coef_fatigue
        self.durees_par_morceau=durees_par_morceau
        self.nombre_pas_par_morceau=nombre_pas_par_morceau
        self.durees = []
        for seg_id in self.durees_par_morceau:
            self.durees += [self.durees_par_morceau[seg_id]] * self.nombre_pas_par_morceau[seg_id]
    
    def calcul_duree(self,etat,senior):
        duree_du_pas=self.durees[etat.index_pas]*self.coef_fatigue[etat.etat_fatigue] #la duree du pas est impactée par la fatigue... est ce que c'est vrai de se dire que plus je suis fatigué, plus je prends du temps à faire un pas ou plutôt de se dire que plus je suis fatigué plus je fais de plus petit pas....
        return duree_du_pas


# État courant du senior
class Etat:
    def __init__(self):
        self.stock_energie = None
        #self.vitesse_actuelle = 0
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

    def step(self, etat, longueur_pas, epoch, coeff_fatigue):
        if etat.stock_energie is None:
            etat.stock_energie = self.senior.stock_energy_initial

        # Choix action pause ou marche
        if etat.en_pause == False and self.strategie_recuperation.doit_se_reposer(etat.etat_fatigue): #si n'est pas encore en pause mais doit se reposer alors lui demander de se reposer
            # parametrage de pause
            etat.en_pause = True
            self.strategie_recuperation.parametrer_pause(etat.etat_fatigue) # en fonction de la stratégie permet de définir tout ce qu'il faut pour le repos
            return self.step(etat, longueur_pas, epoch, coeff_fatigue) # Rappelle immédiatement step en mode pause
        
        # applique la pause
        if etat.en_pause:
            p_transition=self.fatigue_model.get_proba_au_repos(etat.etat_fatigue) #c'est juste pour voir comment se comporte les valeurs
            self.strategie_recuperation.mise_a_jour_pause(etat) 
            return 0, etat,0, p_transition,0,0 #vitesse, etat, energie_depensee,p_transition, energie_cinetique, energie_gravitationnelle
       

        # applique la marche calcul duree
        #action
        duree = self.strategie_duree.calcul_duree(etat,self.senior)
        # Correcteur d'action
        vitesse=(longueur_pas / duree)
        
        # calcul etat suivant
        #etat.vitesse_actuelle = vitesse # virer

        pente = self.pentes[epoch]
        energie_cinetique = self.calculer_energie_cinetique_du_pas(vitesse)
        #energie_cinetique_non_corrigee=self.calculer_energie_cinetique_du_pas(vitesse_non_corrigee)
        energie_gravitationnelle = self.calculer_energie_gravitationnelle_du_pas(pente, longueur_pas)
        energie_depensee = self.calculer_energie_depensee_du_pas(energie_cinetique, energie_gravitationnelle)
        #energie_depensee_non_corrigee=self.calculer_energie_depensee_du_pas(pente, energie_cinetique_non_corrigee, energie_gravitationnelle)
        if etat.stock_energie < energie_gravitationnelle: # A justifier
            raise StopMarche("Ne peux plus continuer")

        etat.stock_energie -= energie_depensee #mise à jour du stock d'énergie
        #print(energie_depensee  )

        if etat.stock_energie <= 0:
            raise StopMarche("Énergie épuisée")

        p_transition = self.fatigue_model.get_proba_fatigue(etat.etat_fatigue, energie_depensee)
        etat.etat_fatigue = self.fatigue_model.mise_a_jour_fatigue_en_mouvement(etat.etat_fatigue, energie_depensee)
        etat.index_pas += 1

        return vitesse, etat, energie_depensee,p_transition,energie_cinetique,energie_gravitationnelle

    def calculer_energie_cinetique_du_pas(self, vitesse):
        return 0.5 * self.senior.mass * vitesse ** 2

    def calculer_energie_gravitationnelle_du_pas(self, pente, longueur_pas):
        return self.senior.mass * longueur_pas * 9.81 * np.sin(pente)

    def calculer_energie_depensee_du_pas(self, energie_cinetique_du_pas, energie_gravitationelle_du_pas):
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
    ax6.set_xlabel("Epoch d")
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
    ax4.set_xlabel("Epoch d")
    ax4.set_ylabel("Vitesse corrigée (m/s)")
    line4, = ax4.plot([], [], label='Vitesse corrigée', color='pink')
    ax4.legend()

    # Subplot 5 : Évolution fatigue
    ax5.set_xlim(0,D_max+200)
    ax5.set_ylim(0, 4)
    ax5.set_xlabel("Epoch d")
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
                x_altitude_repos.append(xdata[i])# data au repos 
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

def run_simulation_once(parcours,senior,etat,pentes_en_pourcentages,coeff_fatigue,fatigue,strategie_de_recup):

    ## Données relatives au parcours

    #convertir les pentes de pourcentages vers le radian
    pentes_en_rad=parcours.pourcentages_en_rad(pentes_en_pourcentages)
    

    #Plot du parcours 
    altitude_parcours=parcours.construire_parcours(pentes_en_rad)
    
    #longeur des pas en fonction des pentes
    longueur_des_pas_par_segments=parcours.calculer_longueur_des_pas_par_segment(pentes_en_pourcentages)
    
    nbre_total_de_pas, nbre_de_pas = parcours.calcul_index_max_D(longueur_des_pas_par_segments)
    
    pentes = parcours.construire_par_pas(pentes_en_rad, nbre_de_pas)
    print(nbre_de_pas)
    long_des_pas_par_pas = parcours.construire_par_pas(longueur_des_pas_par_segments, nbre_de_pas)

    #(self,coef_fatigue,durees_par_morceau=None,nombre_pas_par_morceau=None)
    strategie_de_duree=StrategieConstante(coef_fatigue=coeff_fatigue,durees_par_morceau={0:0.8, 1:1, 2:1.2, 3:0.9, 4:0.9, 5:0.8}, nombre_pas_par_morceau=nbre_de_pas)
    simulation=Simulation(strategie_de_duree, strategie_de_recup, fatigue, senior, pentes)
    
    
    
    

    energie_depensee_liste=[]
    vitesse_de_marche=[]
    energie_restante_au_cours_de_la_marche=[]
    evolution_fatigue=[]
    proba=[]
    energie_cinetique_=[]
    energie_gravitationnelle_=[]
    repos_mask = []
 

    try:
        #print(len(senior1.longueur_des_pas))
        while etat.index_pas < nbre_total_de_pas: # nbTotPas
            #print(etat.index_pas)
            # Cette boucle tourne en fonction du nombre total de pas à effectuer.
            # Lorsqu'on entre dans une pause, la valeur d'index_pas reste constante tout au long de la pause.
            # Par exemple, tant que index_pas vaut 50, la condition (index_pas < 2621) sera vraie pendant toute la pause,
            # donc la boucle continue à s'exécuter sans incrémenter index_pas.
            # Ainsi, index_pas n'est pas incrémenté pendant la pause, sa valeur reste la même jusqu'à la fin de la pause.
            # En conséquence, si la personne doit faire 2621 pas mais qu'elle se repose pendant 100 itérations,
            # la boucle s'exécutera en tout 2721 fois (2621 pas + 100 itérations de pause).
            
        
            vitesse,etat, energie_depensee,p_transition,energie_cinetique,energie_gravitationnelle = simulation.step(etat,long_des_pas_par_pas[etat.index_pas], etat.index_pas , coeff_fatigue)
            
            
            #enregistrement
            energie_depensee_liste.append(energie_depensee)
            vitesse_de_marche.append(vitesse)
            energie_restante_au_cours_de_la_marche.append(etat.stock_energie)
            evolution_fatigue.append(etat.etat_fatigue)
            proba.append(p_transition)
            energie_cinetique_.append(energie_cinetique)
            energie_gravitationnelle_.append(energie_gravitationnelle)
            repos_mask.append(etat.en_pause)
            if not etat.en_pause:
                pass
                
    except StopMarche as e:
        print(f"Senior 1 a dû s'arrêter : {e}")


    df = pd.DataFrame({
        "Énergie dépensée": energie_depensee_liste,
        #"Energie depensee sans fatigue" : energie_depensee_non_corrigee_,
        "Vitesse": vitesse_de_marche,
        #"vitesse non corrigee":vitesse_non_corrigee_,
        
        "Énergie restante": energie_restante_au_cours_de_la_marche,
        "Fatigue": evolution_fatigue,
        "Proba transition/récupération": proba,
        "Enegrice cinetique" : energie_cinetique_,
        "Energie gravitationnelle" : energie_gravitationnelle_
    })

    
    df.to_excel("mes_donnees.xlsx", index=False)

    plot_altitude_parcours=parcours.plot_parcours(pente_des_pas=pentes, longueur_des_pas=long_des_pas_par_pas,D_max=nbre_total_de_pas, altitude=[1000])
    
    animer_evolution_donnees(D_max=nbre_total_de_pas, E_restant=energie_restante_au_cours_de_la_marche, energie_depensee=energie_depensee_liste, vitesse_corrected=vitesse_de_marche, etat_evolution_fatigue=evolution_fatigue, altitude_parcours=plot_altitude_parcours,repos_mask=repos_mask)
    return 



import matplotlib.pyplot as plt

if __name__ == "__main__":
    n_replicates = 1

    senior=Seniors(80, 68, 100000, 5500)
    etat=Etat()

    pentes_en_pourcentages={1:0, 2:-5.24, 3:23.09, 4:15.84, 5:-15.84, 6:0}
    parcours = Parcours(pentes_en_pourcentages, [500, 200, 100, 100,100,500] )
    

    #coeff_fatigue = [1.0, 0.85, 0.65, 0.45, 0.2]

    coeff_fatigue=[1.0, 1.1764, 1.538, 2.2222, 5]
    fatigue=Fatigue()
    strategie_de_recup=StrategieRecuperationFixe(4, 5, fatigue)
    
    
    for rep in range(n_replicates):
        print(f"--- Réplication {rep+1} ---")
        transitions = run_simulation_once(parcours,senior,etat,pentes_en_pourcentages,coeff_fatigue,fatigue,strategie_de_recup)



        
