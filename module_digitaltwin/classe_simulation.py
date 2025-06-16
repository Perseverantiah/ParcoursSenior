
import sys
sys.path.append(r"C:\Users\mahussi.hounkponou\Documents\Repertoire_Python\module_digitaltwin") #pour le tester il faut juste mettre le chemin exacte pour trouver le module en local chez vous.
from module_digitaltwin.classe_strategy import *
import numpy as np




class Simulation:
    """
    Initialise les variables (à la fois du senior et du parcours) pour la simulation.

    """
    def __init__(self):
        strategie=StrategieConstante(duree_constante={1:1, 2:1.1, 3:0.9, 4:0.9, 5:1, 6:0.9})
        duree_par_morceau=strategie.calculer_duree_des_pas()
        self.age = 65
        self.mass = 65   
        self.stock_energy_inital = 100000
        self.maximal_power = 30
        self.matrice_de_transition=np.array([
            [0.7,0.3,0.0,0.0,0.0],
            [0.2,0.6,0.2,0.0,0.0],
            [0.0,0.2,0.6,0.2,0],
            [0.0,0.0,0.2,0.6,0.2],
            [0.0,0.0,0.0,0.2,0.8]
        ])
        self.coeff_vitesse_par_fatigue=[1,0.9,0.75,0.6,0.4]
        # Données d'entrée
        self.nombre_pas_par_morceau = {1:500, 2:500, 3:500, 4:500, 5:500, 6:500}
        
        self.duree_par_morceau = duree_par_morceau
        self.longueur_par_morceau = {1:0.8, 2:0.6, 3:0.3, 4:0.6, 5:0.5, 6:0.8}
        self.pente_par_morceau = {1:0, 2:-0.174533, 3:0.261799, 4:-0.174533, 5:-0.261799, 6:0}

        self.D_max = sum(self.nombre_pas_par_morceau.values())

        # Construire les listes de taille Dmax pour les pentes, la longueur des pas et la durée des pas
        self.duree_des_pas = self.construire_par_pas(self.duree_par_morceau)
        self.longeur_des_pas = self.construire_par_pas(self.longueur_par_morceau)
        self.pente_des_pas = self.construire_par_pas(self.pente_par_morceau)
        

    def construire_par_pas(self, dict_valeurs):
        """
        Permet de construire une liste de taille D_max (le nombre maximal de pas) pour la pente, la longueur_des_pas et la duree_des_pas afin d'avoir ces valeurs pour chacun des pas.

        Args:
            dict_valeurs(dict) : dictionnaire de tableau contenant la valeur x (la valeur de la pente ou de la duree du pas ou de la longueur du pas sur les 500 premiers pas par exemple) pour chaque morceau.
            
        Returns :
            liste (liste) : tableau de taille D_max contenant la valeur x pour chaque pas.
            
        """

        liste = []
        for morceau in range(1, len(self.nombre_pas_par_morceau)+1):
            nb_pas = self.nombre_pas_par_morceau[morceau]
            valeur = dict_valeurs[morceau]
            for pas in range(nb_pas):
                liste.append(valeur)
        return liste