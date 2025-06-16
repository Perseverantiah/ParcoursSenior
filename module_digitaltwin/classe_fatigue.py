import numpy as np
class Fatigue:
    """
    Cette Class permet de décrire l'état de fatigue du senior

    Attributs :
        matrice_de_transition (list) : Cette matrice contient les probas pour passer d'un état à un autre état. 
    
    """
    def __init__(self, matrice_de_transition):
        self.matrice_de_transition = matrice_de_transition

    def mise_a_jour_fatigue(self, etat_actuel):
        """
            Permet de mettre à jour l'état du senior.

            Args :
                etat_actuel (int) : C'est un nombre entre 0 et 4 qui représente l'état du senior à l'étape précédente.
                
            Returns : 
                retourne un entier entre 0 et 4
        """
        return np.random.choice(5, p=self.matrice_de_transition[etat_actuel])