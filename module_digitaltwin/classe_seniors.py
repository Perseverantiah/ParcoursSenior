import numpy as np
from math import ceil
import matplotlib.pyplot as plt
import matplotlib.animation as animation


class Seniors:
    """
    Représente les personnes âgées.

    Attributs:
        age (int): L'âge de la personne.
        mass (float): La masse corporelle en kg.
        longueur_des_pas(liste) : tableau de longueur en mètre de chaque pas
        duree_des_pas (liste) : tableau de la durée de chaque pas en m/s
        stock_energy_inital (float) : La valeur du stock d'énergie initiale du Senior au début de la course
        maximal_power (float) : La puissance maximale du Senior
    """

    def __init__(self, age, mass,longueur_des_pas, duree_des_pas, stock_energy_inital, maximal_power):
        
        """
        Initialise les caractéristiques d'une personne âgée.

        Args:
            age (int): L'âge de la personne.
            mass (float): La masse corporelle en kg.
            longueur_des_pas(liste) : tableau de longueur en mètre de chaque pas
            duree_des_pas (liste) : tableau de la durée de chaque pas en m/s
            stock_energy_inital (float) : La valeur du stock d'énergie initiale du Senior au début de la course
            maximal_power (float) : La puissance maximale du Senior  
        """

        self.age = age
        self.mass = mass
        self.longueur_des_pas=longueur_des_pas
        self.duree_des_pas=duree_des_pas
        self.stock_energy_inital = stock_energy_inital        
        self.maximal_power=maximal_power
    
    def calculer_vitesse_des_pas(self, D_max):
        """
        Permet de calculer la vitesse de chacun des pas

        Args :
            D_max (int) : Le nombre de pas maximal qu'il faut pour faire le parcours
        
        Returns :
        vitesse_des_pas (liste) : tableau contenant la vitesse pour chaque pas 
        
        """
        self.vitesse_des_pas=[]
        for index_d in range(D_max):
            vitesse_du_pas = self.longueur_des_pas[index_d]/self.duree_des_pas[index_d]
            self.vitesse_des_pas.append(vitesse_du_pas)
        return self.vitesse_des_pas

    def calculer_energie_cinetique_du_pas(self, vitesse_du_pas):   
        """
        Calcul l'énergie cinétique d'un pas 
        Args :
            index_pas (int) : l'index du pas (le ième pas du parcours) 

        Returns :
            energie_cinetique(float): l'energie cinétique du pas
        """     
        energie_cinetique = 0.5*self.mass*(vitesse_du_pas)**2
        return energie_cinetique
    
    def calculer_energie_gravitationnelle_du_pas(self, index_d, pente_du_pas):
        """
        Calcul l'énergie gravitationnelle d'un pas 
        Args :
            index_pas (int) : l'index du pas (le ième pas du parcours) 
            pente_du_pas (rad) : la pente

        Returns :
            energie_gravitationnelle (float): énergie gravitationnelle d'un pas 
        """  
        energie_gravitationnelle = self.mass*self.longueur_des_pas[index_d]*9.81*np.sin(pente_du_pas)
        return energie_gravitationnelle
    
    def calculer_energie_depensee_du_pas(self, pente_du_pas, energie_cinetique_du_pas, energie_gravitationelle_du_pas):
        """
        Calcul l'énergie dépensée pour effectuer un pas 
        Args :
            energie_cinetique_du_pas (float) : l'energie cinétique du pas
            energie_gravitationelle_du_pas (float) : l'energie gravitationnelle du pas
            pente_du_pas (rad) : la pente

        Returns :
            energie_gravitationnelle (float): énergie gravitationnelle d'un pas 
        """
        # L'énergie dépensée dépend de la pente

        #1er cas : montée ou plat
        if (energie_gravitationelle_du_pas>=0):
            energie_depensee_du_pas= energie_cinetique_du_pas+energie_gravitationelle_du_pas

        #2e cas : Descente accélération
        elif ( (np.sin(pente_du_pas))<0 and abs(energie_gravitationelle_du_pas)< energie_cinetique_du_pas ):
            energie_depensee_du_pas= energie_cinetique_du_pas-abs(energie_gravitationelle_du_pas)
        
        #3e cas : Descente freinage
        elif ((np.sin(pente_du_pas)<0) and abs(energie_gravitationelle_du_pas)>energie_cinetique_du_pas):
            energie_depensee_du_pas= abs(energie_gravitationelle_du_pas)-energie_cinetique_du_pas

        #4e cas : Descente mais l'énergie cinétique est égale à l'énergie gravitationnelle
        elif ((np.sin(pente_du_pas)<0) and abs(energie_gravitationelle_du_pas)==energie_cinetique_du_pas):
            energie_depensee_du_pas= energie_cinetique_du_pas

        return (energie_depensee_du_pas)
    
    def state_transition(self,f, stock_energy):
            """
            Met à jour l'énergie restante après consommation.

            Args:
                f (float): Énergie consommée.
                stock_energy (float): Stock d'énergie courant.

            Returns:
                stock_energy  (float): Stock d'énergie mis à jour.
            """
            stock_energy-=f
            return stock_energy 

    def feasible_actions(self,stock_energy, Eg):
            """
            Vérifie si l'action est réalisable avec l'énergie disponible.

            Args:
                stock_energy (float): Énergie restante.
                Eg (float): Énergie potentielle requise.

            Returns:
                bool: True si faisable, False sinon.
            """
            if  stock_energy<Eg:
                #print("no more enough energy")
                return False
            return True
        
    