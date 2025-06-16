
from abc import ABC, abstractmethod

class Strategy(ABC):
    """
    Classe de base pour les stratégies de calcul de la durée des pas.
    """
    @abstractmethod
    def calculer_duree_des_pas(self, *args, **kwargs):
        """
        Calcule et retourne la durée des pas en fonction de la stratégie.
        """
        pass

# -------------------------------
# Stratégie 1 : Constante
# -------------------------------

class StrategieConstante(Strategy):
    """
    Stratégie avec durée des pas constante.
    """
    def __init__(self, duree_constante):
        self.duree_constante = duree_constante

    def calculer_duree_des_pas(self, *args, **kwargs):
        return self.duree_constante

# -------------------------------
# Stratégie 2 : Vitesse constante
# -------------------------------

class StrategieVitesseConstante(Strategy):
    """
    Stratégie où la durée des pas dépend de la distance et de la vitesse.
    """
    def __init__(self):
        pass

    def calculer_duree_des_pas(self, distance, vitesse):
        if vitesse <= 0:
            raise ValueError("La vitesse doit être positive.")
        return  (distance / vitesse)
    
# -------------------------------
# Stratégie 3 : Machine Learning    
# -------------------------------

class StrategieML(Strategy):
    """
    Si on a des données historiques (GPS, ...), on peut entraîner un modèle de machine learning (linear regression, random forest, etc.) à prédire la durée en fonction des caractéristiques du tronçon :

        - longueur

        - pente

        - météo
    """
    def __init__(self):
        pass

    def calculer_duree_des_pas(self, distance, vitesse):
        if vitesse <= 0:
            raise ValueError("La vitesse doit être positive.")
        return  (distance / vitesse)

# -------------------------------
#  4 : Optimisation 
# -------------------------------

class StrategieOptimisee(Strategy):
    """
    Stratégie optimisée (placeholder).
    """
    def calculer_duree_des_pas(self, contexte):
        # Ici on pourrait appeler un solveur d'optimisation
        # ou appliquer un algorithme plus complexe.
        # Pour l'instant, on retourne une valeur fixe pour illustration.
        return 42  # valeur fictive à remplacer

