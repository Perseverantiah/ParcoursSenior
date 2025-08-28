import math
import matplotlib.pyplot as plt
import numpy as np
from abc import ABC, abstractmethod
import matplotlib.animation as animation
import pandas as pd

np.random.seed(250)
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
            elif -16 <= val <= -5.5:
                longueurs_des_pas_par_segment.append(0.5)
            elif -5.5 <= val < 0:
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


class StrategyDureeDesPas(ABC):
    @abstractmethod
    def calcul_duree(self, etat,senior):
        pass
class StrategieConstante(StrategyDureeDesPas):
    def __init__(self,durees_par_morceau=None,nombre_pas_par_morceau=None):
        #self.senior=senior
        
        self.durees_par_morceau=durees_par_morceau
        self.nombre_pas_par_morceau=nombre_pas_par_morceau
        self.durees = []
        for seg_id in self.durees_par_morceau:
            self.durees += [self.durees_par_morceau[seg_id]] * self.nombre_pas_par_morceau[seg_id]
    
    def calcul_duree(self,etat,senior):
        duree_du_pas=self.durees[etat.index_pas]  
        return duree_du_pas


# État courant du senior
class Etat:
    def __init__(self):
        self.stock_energie = None
        #self.vitesse_actuelle = 0
       
        self.index_pas = 0
        self.en_pause = False

# Classe stratégie de marche
class StrategieDeMarche(ABC):
    @abstractmethod
    def __init__(self):
        pass

    def calculer_energie_cinetique_du_pas(self, vitesse):
        pass
    def calculer_energie_gravitationnelle_du_pas(self, pente, longueur_pas):
        pass
    def calculer_energie_depensee_du_pas(self, energie_cinetique_du_pas, energie_gravitationelle_du_pas):
        pass
    def faire_un_pas(self,etat,longueur_pas=None):
        pass
    

class StrategieDeMarcheEnergieDepenseeConstante():
    def __init__(self,strategie_duree,senior):
        self.senior=senior
        self.strategie_duree=strategie_duree
        

    def calculer_energie_cinetique_du_pas(self,energie_gravitationnelle_du_pas, energie_depensee_du_pas):
        """
        Calcule l'énergie cinétique d'un pas en fonction de l'énergie gravitationnelle et de l'énergie dépensée.
        
        Paramètres :
            energie_gravitationnelle_du_pas : float
                Energie liée à la pente (positive = montée, négative = descente)
            energie_depensee_du_pas : float
                Energie dépensée par le corps pour effectuer le pas

        Retour :
            float : énergie cinétique du pas

        Exceptions :
            StopMarche : si les conditions physiques ne permettent pas de calculer l'énergie cinétique
        """
        if energie_gravitationnelle_du_pas == 0:
            # Cas plat
            return 0.5 * energie_depensee_du_pas

        elif energie_gravitationnelle_du_pas > 0:
            # Montée
            if energie_depensee_du_pas > energie_gravitationnelle_du_pas:
                return 0.5 * (energie_depensee_du_pas - energie_gravitationnelle_du_pas)
            else:
                raise StopMarche("Énergie dépensée inférieure à énergie gravitationnelle, pas impossible")

        else:
            # Descente
            Ec_star = abs(energie_gravitationnelle_du_pas) # Point où l'énergie gravitationnelle et cinétique s'égalent

            # Candidat accélération
            Ec_acc = 0.5 * (energie_depensee_du_pas + abs(energie_gravitationnelle_du_pas))
            ok_acc = (Ec_acc >= 0) and (Ec_acc > Ec_star)

            # Candidat freinage
            Ec_frein = 0.5 * (abs(energie_gravitationnelle_du_pas) - energie_depensee_du_pas)
            ok_frein = (Ec_frein >= 0) and (Ec_frein < Ec_star)

            if ok_acc and not ok_frein:
                return Ec_acc
            elif ok_frein and not ok_acc:
                return Ec_frein
            elif ok_acc and ok_frein:
                # Cas ambigu : on choisit par défaut l'accélération
                return Ec_acc
            else:
                # Aucun scénario valide : situation impossible physiquement
                raise StopMarche("Impossible de calculer l'énergie cinétique avec ces valeurs")


    def calculer_energie_gravitationnelle_du_pas(self, pente, longueur_pas):
        return self.senior.mass * longueur_pas * 9.81 * np.sin(pente)

    def calculer_energie_depensee_du_pas(self, energie_depensee_du_pas, energie_cinetique_du_pas=None, energie_gravitationelle_du_pas=None):
        return energie_depensee_du_pas
        
    def faire_un_pas(self,etat,longueur_pas=None,pente=None,energie_depensee_du_pas=None,vitesse=None, duree=None):

        energie_depensee = self.calculer_energie_depensee_du_pas(energie_depensee_du_pas)
        energie_gravitationnelle = self.calculer_energie_gravitationnelle_du_pas(pente, longueur_pas)
        energie_cinetique= self.calculer_energie_cinetique_du_pas(energie_gravitationnelle,energie_depensee)
        vitesse=np.sqrt(2*energie_cinetique/self.senior.mass)
        
        etat.stock_energie -= energie_depensee #mise à jour du stock d'énergie

        if etat.stock_energie <= 0:
            raise StopMarche("Énergie épuisée")

        
        etat.index_pas += 1
        return  vitesse, etat, energie_depensee,  energie_cinetique, energie_gravitationnelle



class StrategieVitesseDeMarcheConstante():
    def __init__(self,strategie_duree,senior, ):
        self.senior=senior
        self.strategie_duree=strategie_duree


    def calculer_energie_cinetique_du_pas(self, vitesse):
        return 0.5 * self.senior.mass * vitesse ** 2

    def calculer_energie_gravitationnelle_du_pas(self, pente, longueur_pas):
        return self.senior.mass * longueur_pas * 9.81 * np.sin(pente)

    def calculer_energie_depensee_du_pas(self, energie_cinetique_du_pas, energie_gravitationelle_du_pas):
        if energie_gravitationelle_du_pas >= 0:
            return 2*energie_cinetique_du_pas + energie_gravitationelle_du_pas
        elif abs(energie_gravitationelle_du_pas) < energie_cinetique_du_pas:
            return 2*energie_cinetique_du_pas - abs(energie_gravitationelle_du_pas)
        else :
            return abs(energie_gravitationelle_du_pas) 

        
    def faire_un_pas(self,etat,longueur_pas,pente,*,energie_depensee_du_pas=None,vitesse=None,duree=None):

        energie_cinetique = self.calculer_energie_cinetique_du_pas(vitesse)
        energie_gravitationnelle = self.calculer_energie_gravitationnelle_du_pas(pente, longueur_pas)
        energie_depensee = self.calculer_energie_depensee_du_pas(energie_cinetique, energie_gravitationnelle)
        #energie_depensee_non_corrigee=self.calculer_energie_depensee_du_pas(pente, energie_cinetique_non_corrigee, energie_gravitationnelle)
        if etat.stock_energie < energie_gravitationnelle: # A justifier
            raise StopMarche("Ne peux plus continuer")

        etat.stock_energie -= energie_depensee #mise à jour du stock d'énergie
        #print(energie_depensee  )

        if etat.stock_energie <= 0:
            raise StopMarche("Énergie épuisée")

        etat.index_pas += 1
        return vitesse, etat, energie_depensee,energie_cinetique,energie_gravitationnelle


class StrategieDeMarcheDureePredefinie():
    def __init__(self, strategie_duree, senior):
        self.senior = senior
        self.strategie_duree = strategie_duree
        

    def calculer_energie_cinetique_du_pas(self, vitesse):
        return 0.5 * self.senior.mass * vitesse ** 2

    def calculer_energie_gravitationnelle_du_pas(self, pente, longueur_pas):
        return self.senior.mass * longueur_pas * 9.81 * np.sin(pente)

    def calculer_energie_depensee_du_pas(self, energie_cinetique_du_pas, energie_gravitationelle_du_pas):
        if energie_gravitationelle_du_pas >= 0:
            return 2*energie_cinetique_du_pas + energie_gravitationelle_du_pas
        elif abs(energie_gravitationelle_du_pas) < energie_cinetique_du_pas:
            return 2*energie_cinetique_du_pas - abs(energie_gravitationelle_du_pas)
        else :
            return abs(energie_gravitationelle_du_pas)
        
    def faire_un_pas(self, etat, longueur_pas, pente, duree,vitesse=None, energie_depensee_du_pas=None):
        vitesse = longueur_pas / duree

        energie_cinetique = self.calculer_energie_cinetique_du_pas(vitesse)
        energie_gravitationnelle = self.calculer_energie_gravitationnelle_du_pas(pente, longueur_pas)
        energie_depensee = self.calculer_energie_depensee_du_pas(energie_cinetique, energie_gravitationnelle)

        if etat.stock_energie < energie_gravitationnelle:
            raise StopMarche("Ne peux plus continuer")

        etat.stock_energie -= energie_depensee
        if etat.stock_energie <= 0:
            raise StopMarche("Énergie épuisée")

        
        etat.index_pas += 1

        return vitesse, etat, energie_depensee,  energie_cinetique, energie_gravitationnelle


class Simulation:
    def __init__(self, strategie_duree, senior, pentes, strategiedemarche):
        self.strategie_duree = strategie_duree
        
        self.senior = senior
        self.pentes = pentes
        self.strategiedemarche = strategiedemarche

    def policy(self, etat, epoch):
        """
        Renvoie la durée du pas .
        """
        if etat.en_pause is False: 

            duree = self.strategie_duree.calcul_duree(etat, self.senior)
            return "marche", duree

    def step(self, etat, longueur_pas, epoch, energie_depensee_cible=None, vitesse=None):
        if etat.stock_energie is None:
            etat.stock_energie = self.senior.stock_energy_initial

        action, duree = self.policy(etat, epoch)

        if action == "pause":
            
            
            
            return 0, etat, 0,  0, 0

        # marche
        vitesse, etat, energie_depensee, energie_cinetique, energie_gravitationnelle = \
            self.strategiedemarche.faire_un_pas(etat, longueur_pas=longueur_pas,pente= self.pentes[epoch], duree=duree,vitesse=vitesse, energie_depensee_du_pas=energie_depensee_cible)
        
        return vitesse, etat, energie_depensee,  energie_cinetique, energie_gravitationnelle

#----------------------------------------------------Plot------------------------------------------------------------------



def animer_evolution_donnees(D_max, E_restant, energie_depensee, vitesse, altitude_parcours):
    
    fig, (ax1, ax2, ax3,ax4) = plt.subplots(4, 1, figsize=(10, 8), sharex=True)
    fig.suptitle("Évolution synchronisée des données")

    # Subplot 1 : Altitude
    ax1.set_xlim(0, D_max+200)
    ax1.set_ylim(min(altitude_parcours), max(altitude_parcours) + 10)
    ax1.set_ylabel("Parcours réalisé")
    line1, = ax1.plot([], [], label='Altitude', color='orange')
    
    ax1.legend()

    # Subplot 2 : Vitesse 
    ax2.set_xlim(0, D_max+200)
    ax2.set_ylim(0, max(vitesse) + 1)
    ax2.set_xlabel("Epoch d")
    ax2.set_ylabel("Vitesse  (m/s)")
    line2, = ax2.plot([], [], label='Vitesse ', color='pink')
    ax2.legend()


    # Subplot 3 : Énergie dépensée
    ax3.set_xlim(0, D_max)
    ax3.set_ylim(0, max(energie_depensee) + 100)
    ax3.set_ylabel("Énergie dépensée (J)")
    line3, = ax3.plot([], [], label='Énergie dépensée', color='red')
    ax3.legend()

    # Subplot 4 : Énergie restante
    
    ax4.set_xticks(range(0, D_max + 200, 100))
    ax4.set_yticks(range(0, int(max(E_restant)) + 10, 10000))
    ax4.set_ylabel("Énergie restante (J)")
    ax4.tick_params(axis='x', labelsize=8)
    ax4.set_xlabel("Epoch d")
    line4, = ax4.plot([], [], label='Énergie restante', color='green')
    ax4.legend()

    # Données animées
    xdata, y1, y2, y3, y4= [], [], [], [], []

    # Fonction d'initialisation
    def init():
        for line in (line1, line2, line3, line4):
            line.set_data([], [])
        return line1, line2,  line3, line4

    def update(frame):

    # Sécurité : ne pas aller au-delà de la taille des données
        if frame >= len(altitude_parcours) :
            return line1, line2, line3, line4

        xdata.append(frame)
        y4.append(E_restant[frame])
        y3.append(energie_depensee[frame])
        y2.append(vitesse[frame])
        y1.append(altitude_parcours[frame])

        line1.set_data(xdata, y1)
        line2.set_data(xdata, y2)
        line3.set_data(xdata, y3)
        line4.set_data(xdata, y4)

        x_altitude_marche = []
        y_altitude_marche = []
     

        for i in range(len(xdata)):
            x_altitude_marche.append(xdata[i])
            y_altitude_marche.append(y1[i])

        line1.set_data(x_altitude_marche, y_altitude_marche)  # orange (marche normale)
        
        return line1, line2, line3, line4


    # Lancement de l'animation
    ani = animation.FuncAnimation(
        fig, update, frames=len(E_restant),
        init_func=init, blit=True, interval=2, repeat=False
    )

    plt.tight_layout(rect=(0.0, 0.03, 1.0, 0.95))
    plt.grid(True)
    plt.show()
#------------------------------------------------------Plot-------------------------------------------------------------------

def run_simulation_once(parcours, senior, etat, pentes_en_pourcentages,strategie_de_marche, strategie_duree,energie_depensee_cible=None,vitesse=None):
    import pandas as pd
    import matplotlib.pyplot as plt

    # --- Données relatives au parcours ---
    pentes_en_rad = parcours.pourcentages_en_rad(pentes_en_pourcentages)
    altitude_parcours = parcours.construire_parcours(pentes_en_rad)

    longueur_des_pas_par_segments = parcours.calculer_longueur_des_pas_par_segment(pentes_en_pourcentages)
    nbre_total_de_pas, nbre_de_pas = parcours.calcul_index_max_D(longueur_des_pas_par_segments)

    pentes = parcours.construire_par_pas(pentes_en_rad, nbre_de_pas)
    long_des_pas_par_pas = parcours.construire_par_pas(longueur_des_pas_par_segments, nbre_de_pas)

    # --- Création de la simulation ---
    simulation = Simulation(
        strategie_duree=strategie_duree,
        
        senior=senior,
        pentes=pentes,
        strategiedemarche=strategie_de_marche
    )

    # --- Initialisation des enregistrements ---
    energie_depensee_liste = []
    vitesse_de_marche = []
    energie_restante_au_cours_de_la_marche = []
   
    proba = []
    energie_cinetique_ = []
    energie_gravitationnelle_ = []
    

    vitesse_cible=vitesse

    print(longueur_des_pas_par_segments)
    try:
        while etat.index_pas < nbre_total_de_pas:
            vitesse, etat, energie_depensee,  energie_cinetique, energie_gravitationnelle = simulation.step(
                etat,
                long_des_pas_par_pas[etat.index_pas],
                etat.index_pas,
            energie_depensee_cible=energie_depensee_cible,vitesse=vitesse_cible
            )

            # Enregistrement
            energie_depensee_liste.append(energie_depensee)
            vitesse_de_marche.append(vitesse)
            energie_restante_au_cours_de_la_marche.append(etat.stock_energie)
            
            energie_cinetique_.append(energie_cinetique)
            energie_gravitationnelle_.append(energie_gravitationnelle)

    except StopMarche as e:
        print(f"Senior a dû s'arrêter : {e}")

    # --- Export vers Excel ---
    df = pd.DataFrame({
        "Énergie dépensée": energie_depensee_liste,
        "Vitesse": vitesse_de_marche,
        "Énergie restante": energie_restante_au_cours_de_la_marche,
        "Energie cinétique": energie_cinetique_,
        "Energie gravitationnelle": energie_gravitationnelle_
    })

    df.to_excel("mes_donnees_effort.xlsx", index=False)

    # --- Animation et visualisation ---
    plot_altitude_parcours = parcours.plot_parcours(
        pente_des_pas=pentes,
        longueur_des_pas=long_des_pas_par_pas,
        D_max=nbre_total_de_pas,
        altitude=[1000]
    )

    animer_evolution_donnees(
        D_max=nbre_total_de_pas,
        E_restant=energie_restante_au_cours_de_la_marche,
        energie_depensee=energie_depensee_liste,
        vitesse=vitesse_de_marche,
        altitude_parcours=plot_altitude_parcours
    )

    
    return  




import matplotlib.pyplot as plt

if __name__ == "__main__":
    n_replicates = 1
    senior = Seniors(80, 68, 200000, 5500)
    pentes_en_pourcentages = {1:0, 2:-5.24, 3:23.09, 4:15.84, 5:-15.84, 6:0}
    parcours = Parcours(pentes_en_pourcentages, [500, 200, 100, 100, 100, 500])
   

    

    for rep in range(n_replicates):
        etat = Etat()
        
        #strategie_de_recup = StrategieRecuperationSeuilDouble(4,1,fatigue)

        # 1. construire d'abord les pentes pour calculer les pas
        pentes_en_rad = parcours.pourcentages_en_rad(pentes_en_pourcentages)
        longueur_des_pas_par_segments = parcours.calculer_longueur_des_pas_par_segment(pentes_en_pourcentages)
        _, nbre_de_pas = parcours.calcul_index_max_D(longueur_des_pas_par_segments)

        # 2. créer la stratégie de durée ici
        strategie_duree = StrategieConstante(
            
            durees_par_morceau={0:0.8, 1:1, 2:1.2, 3:0.9, 4:0.9, 5:0.8},
            nombre_pas_par_morceau=nbre_de_pas
        )

        # 3. ensuite la stratégie de marche
        strategie_de_marche = StrategieDeMarcheDureePredefinie(
            strategie_duree=strategie_duree,
            senior=senior)

        #strategie_de_marche=StrategieDeMarcheEnergieDepenseeConstante(
            #strategie_duree=strategie_duree,
            #senior=senior
        #)

        #strategie_de_marche=StrategieVitesseDeMarcheConstante(
            #strategie_duree=strategie_duree,
            #senior=senior)

        print(f"--- Réplication {rep+1} ---")
        transitions = run_simulation_once(
            parcours, senior, etat, pentes_en_pourcentages,
            
            strategie_de_marche=strategie_de_marche, strategie_duree=strategie_duree,energie_depensee_cible=89,vitesse=0.6
        )