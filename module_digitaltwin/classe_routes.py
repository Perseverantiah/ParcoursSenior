import numpy as np
from math import ceil
import matplotlib.pyplot as plt
import math


class Routes:
    """
    Initialise les caractéristiques du parcours.

    Attributs:
        D_max (int): Le nombre de pas.
        pente_des_pas (liste): tableau des pentes à chaque pas.
            
    """
    def __init__(self, D_max, pente_des_pas):
        # 
        self.D_max=D_max
        self.pente_des_pas=pente_des_pas
        
    def construire_parcours(self,pente_des_pas, longueur_des_pas,D_max, altitude=[1000]):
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