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
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.animation as animation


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

    def __init__(self, D_max):
        """
    Initialise les variables associées à l'itinéraire.

    Args:
        nbre_pas_max (int) : Dmax le nombre de pas qu'il faut au senior pour faire le parcours
        """
        
        self.D_max=D_max         # Distance Totale à parcourir


    def construire_l_d(self, D_max, nb_pas_par_segment, longueur_pas_segment):

        """
        Construit la liste longeur_pas_by_d de taille D_max, en remplissant chaque portion
        avec la bonne longueur de pas selon les segments.

        Args:
            Dmax (int): nombre total de pas
            nb_pas_par_segment (dict): {segment_index: nb_pas}
            longueur_pas_segment (dict): {segment_index: longueur de pas}

        Returns:
            l_d (list): liste des longueurs de pas, de taille D_max
        """
        longeur_pas_by_d = []
        for segment in range(1, len(nb_pas_par_segment)+1):
            nb_pas = nb_pas_par_segment[segment]
            longueur = longueur_pas_segment[segment]
            for _ in range(nb_pas):
                longeur_pas_by_d.append(longueur)

        # Vérification (optionnel)
        assert len(longeur_pas_by_d) == D_max, f"Erreur : taille de l_d = {len(longeur_pas_by_d)} ≠ D_max = {D_max}"
        return longeur_pas_by_d  

        
    def construire_t_d(self, D_max, nb_pas_par_segment, temps_par_segment):
        """
        Construit la liste t_d de taille D_max.

        Args:
            D_max (int): nombre total de pas
            nb_pas_par_segment (dict): {segment_index: nb_pas}
            temps_par_segment (dict): {segment_index: temps d'un de pas}

        Returns:
            t_d (list): liste des longueurs de pas, de taille D_max
        """
        t_d = []
        for segment in range(1, len(nb_pas_par_segment)+1):
            nb_pas = nb_pas_par_segment[segment]
            t = temps_par_segment[segment]
            for _ in range(nb_pas):
                t_d.append(t)

        # Vérification (optionnel)
        assert len(t_d) == D_max, f"Erreur : taille de l_d = {len(t_d)} ≠ D_max = {D_max}"
        return t_d


    def construire_pente(self, D_max, nb_pas_par_segment, pente_par_segment):
        """
        Construit la liste pente_d de taille D_max qui enregistre la pente à chaque pas.

        Args:
            D_max (int): nombre total de pas
            nb_pas_par_segment (dict): {segment_index: nb_pas}
            pente_par_segment (dict): {segment_index: pente par segment}

        Returns:
            pente_d (list): liste des pentes par pas, de taille D_max
        """
        pente_d = []
        for segment in range(1, len(nb_pas_par_segment)+1):
            nb_pas = nb_pas_par_segment[segment]
            pente = pente_par_segment[segment]
            for _ in range(nb_pas):
                pente_d.append(pente)

        # Vérification (optionnel)
        assert len(pente_d) == D_max, f"Erreur : taille de l_d = {len(pente_d)} ≠ D_max = {D_max}"
        return pente_d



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

    def vitesse (self, longueur_pas,temps_pas ):
        """
        Calcule la vitesse à chaque pas en fonction de la longueur de pas par segment et du temps que prend chaque pas.

        Args:
            longueur_pas(float): la longueur du pas
            t_at_d (float): le temps pour faire le pas

        Returns:
            list: liste des vitesses pour chaque pas.
        """
        return longueur_pas/temps_pas if temps_pas!=0 else 0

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
        elif r_d <0 and r_d>=-1:
            choix = "desc accélération"
        elif r_d==0 :
            choix = "plat"
        elif r_d<-1 and r_d>-2 :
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

    ## Definition des variables du senior
features= FeaturesElderly(age=65, mass=65,longueur_pas={1:0.6, 2 :0.7, 3: 0.5, 4:0.4, 5: 0.5, 6:0.6})
state=StateVariables(stock_energy_inital=20000, maximal_power=30)



    ## Definition des variables du parcours
    ##D_max  Le nombre maximal de pas que doit faire le senior sur le parcours
parcours = RouteVariables(D_max=3000)
nb_pas_par_segment={1:500, 2 :500, 3: 500, 4:500, 5: 500, 6:500}
longueur_pas_segment=features.longueur_pas
temps_par_segment = {1:1, 2 : 1.1 , 3:0.9, 4:0.9, 5:1, 6:0.9}
pente_par_segment={1:0 , 2 :-0.0174533, 3:0.0174533, 4:0.0174533, 5:0, 6:-0.0349066}

#print(parcours.D_max)

longueur_pas_by_pas=parcours.construire_l_d(D_max = parcours.D_max ,nb_pas_par_segment=nb_pas_par_segment, longueur_pas_segment=longueur_pas_segment )
#print(longueur_pas_by_pas[501])

temps_par_pas= parcours.construire_t_d(D_max = parcours.D_max, nb_pas_par_segment=nb_pas_par_segment, temps_par_segment=temps_par_segment)
#print(temps_par_pas[501])

pente_par_pas=parcours.construire_pente(D_max = parcours.D_max, nb_pas_par_segment=nb_pas_par_segment, pente_par_segment=pente_par_segment)
#print(pente_par_pas[501])


seniorWalking=SeniorWalking(features=features, state=state, route=parcours)


def main():

    save_stock_energy=[] # This variable saves each calculated remaining energy value 
    save_nbre_metre =[]  # Permet d'enregistrer a chaque pas le nombre de mètre qui ont été parcouru jusque là
    vitesse_all_parcours=[]
    Energie_cinectic=[]
    Energie_gravit=[]
    for i in range (parcours.D_max):
        nbre_metre = i*longueur_pas_by_pas[i]
        print(longueur_pas_by_pas[i],temps_par_pas[i])
        vitesse=seniorWalking.vitesse(longueur_pas=longueur_pas_by_pas[i], temps_pas=temps_par_pas[i])
        #print(vitesse)
        vitesse_all_parcours.append(vitesse)
        #print(vitesse_all_parcours)

        Ec=seniorWalking.cinetic_energy(v=vitesse)
        Energie_cinectic.append(Ec)
        Eg=seniorWalking.gravitational_energy(d=longueur_pas_by_pas[i],r_d=pente_par_pas[i])
        Energie_gravit.append(Eg)


        choix=SeniorWalking.determine_choix(r_d=pente_par_pas[i], v=vitesse)
        f=seniorWalking.consumption_energy(Ec=Ec, Eg=Eg, choix=choix)
        #print(Eg) Debbuging

        if not seniorWalking.feasible_actions(stock_energy=state.stock_energy_inital, Eg=Eg):
            print("not enough energy")
            break
        #print(state.stock_energy_inital)    Debbuging

        save_stock_energy.append(float(state.stock_energy_inital))
        save_nbre_metre.append(nbre_metre)


        #print(save_stock_energy)
        new_stock=seniorWalking.state_transition(f=f, stock_energy=state.stock_energy_inital)
        state.stock_energy_inital=new_stock

        # Pour visualisation
        df=pd.DataFrame(
            {
                
                "nbre_de_metre":save_nbre_metre ,
                "vitesse_pas":vitesse_all_parcours,
                "Ec_pas":Energie_cinectic,
                "Eg_pas":Energie_gravit,
                "E_restant":save_stock_energy



            }
        )
        #print(f" le nbre de pas {i}, le nombre de metre {save_nbre_metre[i]} , l'energie totale restante est {new_stock}")
        print(df)


# Plot

    #pas = list(range(parcours.D_max))
    vitesse = df["vitesse_pas"]       # m/s
    nombre_de_metre = df["nbre_de_metre"]   # 
    E_restant = df["E_restant"]  # m

    # Création de la figure
    fig, ax = plt.subplots()
    ax.set_xlim(0, parcours.D_max)
    ax.set_ylim(0, max(max(vitesse), max(nombre_de_metre), max(E_restant)) + 10)
    ax.set_xlabel("Pas")
    ax.set_title("Évolution de la marche du senior")
    line1, = ax.plot([], [], label='Vitesse (m/s)', color='blue')
    line2, = ax.plot([], [], label='nombre_de_metre', color='red')
    line3, = ax.plot([], [], label='E_restant (J)', color='green')
    ax.legend()

    # Conteneurs de données
    xdata, ydata1, ydata2, ydata3 = [], [], [], []

    # Fonction d'initialisation
    def init():
        line1.set_data([], [])
        line2.set_data([], [])
        line3.set_data([], [])
        return line1, line2, line3

    # Fonction d'animation
    def update(frame):
        xdata.append(frame)
        ydata1.append(vitesse[frame])
        ydata2.append(nombre_de_metre[frame])
        ydata3.append(E_restant[frame])

        line1.set_data(xdata, ydata1)
        line2.set_data(xdata, ydata2)
        line3.set_data(xdata, ydata3)
        return line1, line2, line3

    ani = animation.FuncAnimation(
        fig, update, frames=len(E_restant),
        init_func=init, blit=True, interval=100  # 100 ms entre chaque image
    )

    plt.show()

if __name__=="__main__":
    main()

