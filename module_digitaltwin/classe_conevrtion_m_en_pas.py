def calcul_index_max_D(self, n,longueur_pas_segment, longueur_segment):
        """
        Cette fonction permet de calculer le nombre d'epoch soit le nombre total de pas que fera le senior pour parcourir la distance totale et ce, en fonction de la longeueur de pas par segment et de la longueur du segment

        Args :
            n(int) : le nombre de segments qui constitue les subdivisions de notre parcours.
            longueur_segment(dict) : dictionnaire contenant la longueur de chaque segment
            longueur_pas_segment(dict) : Renvoie un dictionnaire de taille n contenant la longueur de pas par segment
        return :
            D_max (int) : le nombre total de pas que doit faire le senior sur le parcours
            index_longueur_pas (dict): chaque valeur du dictionnaire représente le nombre total de pas fait sur un segment
        """
        D_max=0
        index_longueur_pas={}
        for i in range (1,n+1):
            print(longueur_segment[i])
            print(longueur_pas_segment[i])
            index_longueur_pas[i]=ceil(longueur_segment[i]/longueur_pas_segment[i])
            D_max=D_max+index_longueur_pas[i]
            print(D_max, index_longueur_pas)
        return (D_max, index_longueur_pas)
        