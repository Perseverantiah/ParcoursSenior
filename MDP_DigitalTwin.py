# first class : features_elderly
# second class : state_variables
# third class : route_variables

### => Commentaire RP

### d index  = 0,1,2,...,D
### longueur_pas(d) = distance du pas à l'index d
### t(d) = durée pour parcourir la distance à l'index d (la distance à l'index d=longueur_pas(d))
### r(d) = angle de la pente



import numpy as np
from math import ceil
class FeaturesElderly:
    """
    Représente les caractéristiques physiques d'une personne âgée.

    Attributs:
        age (int): L'âge de la personne.
        mass (float): La masse corporelle en kg.
    """

    def __init__(self, age, mass,longueur_pas):
        
        """
        Initialise les caractéristiques d'une personne âgée.

        Args:
            age (int): Âge de la personne.
            mass (float): Masse corporelle en kg.
            longueur_pas (float) : La longu__eur du pas du Senior si on part du Principe que la longueur de pas est constante.
        """

        self.age = age
        self.mass = mass
        self.longueur_pas=longueur_pas
    
    def longueur_pas_by_segment(self,n):

        """
        Cette fonction permet de définir la longeur de pas du senior en supposant que celle cii n'est pas constante.

        Args :
            n(int) : le nombre de segments qui constitue les subdivisions de notre parcours. Par exemple notre sentier de 1000m à n=3 segments qui sont une première montée un plat et une montée enfin.

        return longueur_pas_segment(dict) : Renvoie un dictionnaire de taille n contenant la longueur de pas par segment
        """
        longueur_pas_segment = {}

        for i in range(1, n + 1):
            longueur_pas_segment[i] = float(input(f"Saisissez la longueur de pas du senior sur le segment {i} : "))
        return longueur_pas_segment

class StateVariables:
    """
    Contient les variables d'état de la simulation.

    Attributs:
        stock_energy_initial (float): Énergie initialement disponible.
        maximal_power (float): Puissance maximale que la personne peut utiliser.
    """ 
    def __init__(self, stock_energy_inital, maximal_power):
        """
        Initialise les variables d'état.

        Args:
            stock_energy_initial (float): Réserve d'énergie de départ.
            maximal_power (float): Puissance maximale utilisable.
        """
        self.stock_energy_inital = stock_energy_inital 
        self.maximal_power=maximal_power


    
class RouteVariables:
    """
    Représente les variables associées à l'itinéraire.

    Attributs:
        r_d (float): Pente du segment (en radians).
        D (float): Distance totale (en mètres).
    """ 

    def __init__(self, longueur_parcours):
        """
    Initialise les variables associées à l'itinéraire.

    Args:
        r_d (float): Pente du segment (en radians).
        longueur_parcours (float): Distance totale (en mètres).
        """
        
        self.longueur_parcours=longueur_parcours          # Distance Totale à parcourir

    def longeur_segment(self, n):
        """
        Cette fonction permet de définir la longeur de chaque segment.

        Args :
            n(int) : le nombre de segments qui constitue les subdivisions de notre parcours. Par exemple notre sentier de 1000m à n=3 segments qui sont une première montée un plat et une montée enfin.

        return longueur_segment(liste) : Renvoie une liste contenant la longueur de chaque segment
        """

        longueur_segment={}
        for i in range(1,n+1):
            longueur_segment[i]=float(input(f"Saisissez la longeur du segment {i} : "))
        return longueur_segment
    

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
            print(i)
            print(longueur_segment[i])
            print(longueur_pas_segment[i])
            index_longueur_pas[i]=ceil(longueur_segment[i]/longueur_pas_segment[i])
            D_max=D_max+index_longueur_pas[i]
            print(D_max, index_longueur_pas)
        return (D_max, index_longueur_pas)
        

        
    def pente_by_segment(self, index_longueur_pas):
        """
        Cette fonction permet d'enregistrer la pente correspondant à chaque segment

        Args :
            index_longueur_pas (dict): chaque valeur du dictionnaire représente le nombre total de pas fait sur un segment
        return :
            r_d (rad) : les pentes par segment
            
        """
        r_d={}
        for i in range(1,(len(index_longueur_pas)+1)):
            r_d[i]= float(input(f"Entrez la pente correspondant au segment {i} en rad : " ))
        return r_d


    def time_at_d(self, index_longueur_pas):
        """
        Elle permet d'enregistrer le temps que fait chaque pas par segment. Par exemple pour les 500 premiers mètres, la taille du pas est 0.6 et chaque pas sur ce segment prend t_d=1.2
        Args :
            index_longueur_pas (dict): chaque valeur du dictionnaire représente le nombre total de pas fait sur un segment
        return :
            t_d (s) : Un dictionnaire de valeur contenant le temps mis pour chaque pas sur un segment donné.

        """

        t_d={}
        for i in range(1, (len(index_longueur_pas)+1)):
            t_d[i]=float(input(f"Entrez le temps mis par un pas sur le segment {i} en s : " ))
        return t_d
        



class SeniorWalking():
    """
    Simule la marche d'une personne âgée sur un parcours donné.
    """
    def __init__(self, features, state, route):
        """
        Initialise la simulation.

        Args:
            features (FeaturesElderly): Caractéristiques physiques.
            state (StateVariables): Variables d'état.
            route (RouteVariables): Variables de la route.
        """
        self.features = features
        self.state = state
        self.route = route

    def vitesse (self, longueur_pas_segment, index_longueur_pas, t_at_d):
        """
        Calcule la vitesse à chaque pas en fonction de la longueur de pas par segment et du temps que prend chaque pas.

        Args:
            longueur_pas_segment (dict): clé = numéro du segment (par exemple segment 1), valeur = longueur de pas sur ce segment (par exemple 0.6).
            index_longueur_pas (dict): clé = numéro du segment, valeur = nombre de pas total sur ce segment.
            t_at_d (dict): clé = numéro du segment, valeur = le temps pris pas les pas sur ce segment.

        Returns:
            list: liste des vitesses pour chaque pas.
        """
        index=1
        vitesse_pas=[]
        for i in range(1, (len(longueur_pas_segment)+1)):
            lng_pas=longueur_pas_segment[i]
            nbre_pas_segment=index_longueur_pas[i]
            for j in range (1, nbre_pas_segment+1):
                t=t_at_d[index]
                v=lng_pas/t if t!=0 else 0
                vitesse_pas.append(v)
            index +=1


        return vitesse_pas

    def cinetic_energy(self, v):
        """
        Calcule l'énergie cinétique.

        Args:
            v (float): Vitesse (m/s).

        Returns:
            float: Énergie cinétique (J).
        """
        Ec = 0.5*self.features.mass*(v)**2
        return Ec
    
    def gravitational_energy(self,d,r_d):
        """
        Calcule l'énergie potentielle gravitationnelle selon la pente.

        Args:
            d (float): Distance parcourue (m).
            r_d (float): Angle de pente (rad).

        Returns:
            Eg(float): Énergie potentielle gravitationnelle (J).
        """

        Eg= self.features.mass*d*np.sin(r_d)
        return Eg

    def determine_choix(r_d, v):
        """
        Détermine le type de terrain et l'action correspondante.

        Args:
            r_d (float): Pente (rad).
            v (float): Vitesse (m/s).

        Returns:
            str: Type d'action ("montée", "desc accélération", etc.).
        """
        if r_d>0:
            choix = "montée"
        elif r_d >0 and v>2.5:
            choix = "desc accélération"
        elif r_d==0 :
            choix = "plat"
        else :
            choix = "desc freinage"

        return choix


    def consumption_energy(self,Ec, Eg, choix):
        """
        Calcule l'énergie consommée en fonction du type d'effort.

        Args:
            Ec (float): Énergie cinétique (J).
            Eg (float): Énergie potentielle gravitationnelle (J).
            choix (str): Type d'action.

        Returns:
            f (float): Énergie totale dépensée (J).
        """
        if choix == "montée":
            f= Ec+Eg
        elif choix =="desc accélération":
            f=Ec-Eg
        elif choix == "desc freinage":
            f=Eg-Ec
        elif choix == "plat":
            f = Ec
        else:
            raise ValueError(f"Choix invalide : {choix}")
        return f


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
            print("no more enough energy")
            return False
        return True


# Definition of Global Variables

n=6 #

    ## Définition des paramètres liés au senior
feature=FeaturesElderly(age=85, mass=75, longueur_pas=1) # 
state=StateVariables(stock_energy_inital=50000, maximal_power=30)
longueur_pas_segment=feature.longueur_pas_by_segment(n=n)
print(longueur_pas_segment)   

    ## Définition des paramètres liés à l'itinéraire

parcours=RouteVariables(longueur_parcours=3000) # Def du parcours
longueur_chaque_segment=parcours.longeur_segment(n=n) # Enregistrement de la longeur de pas sur chaque segment
D_max, index_longueur_pas=parcours.calcul_index_max_D(n=n, longueur_pas_segment=longueur_pas_segment, longueur_segment=longueur_chaque_segment) # Damx nombre maximal de pas et index_longueur_pas contient les nombres de pas par segment
#print(D_max)
#print(index_longueur_pas)

pente_segment=parcours.pente_by_segment(index_longueur_pas) # Enregistrement de la pente de chaque segment
print(pente_segment) #Debugging
t_at_d=parcours.time_at_d(index_longueur_pas)# Enregistrement du temps pris pas un pas sur chacun des segments
print(t_at_d) #Debugging

# Simulation 

    ## Calcul de la vitesse de chaque pas du senior
    ## Création de l'objet SeniorWalking combinant les paramètres de la personne, son état énergétique et le parcours
seniorwalking=SeniorWalking(features=feature, state=state,route=parcours)

vitesse_par_pas=seniorwalking.vitesse(longueur_pas_segment=longueur_pas_segment,index_longueur_pas=index_longueur_pas,t_at_d=t_at_d)

print(vitesse_par_pas) #Debuggging



def main():
    save_stock_energy=[] # This variable saves each calculated remaining energy value 
    
    for i in range (len(D_max)):

        Ec=seniorwalking.cinetic_energy(v=vitesse_par_pas[i])
        Eg=seniorwalking.gravitational_energy(d,r_d=pente_segment[i+1])

        choix=SeniorWalking.determine_choix(r_d=r, v=v)
        f=seniorwalking.consumption_energy(Ec=Ec, Eg=Eg, choix=choix)
        #print(Eg) Debbuging

        if not seniorwalking.feasible_actions(stock_energy=state.stock_energy_inital, Eg=Eg):
            print("not enough energy")
            break
        #print(state.stock_energy_inital)    Debbuging
        save_stock_energy.append(float(state.stock_energy_inital))
        #print(save_stock_energy)
        new_stock=seniorwalking.state_transition(f=f, stock_energy=state.stock_energy_inital)
        state.stock_energy_inital=new_stock



if __name__=="__main__":
    main()
