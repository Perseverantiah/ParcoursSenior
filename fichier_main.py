import sys
path=r"C:\Users\mahussi.hounkponou\Documents\Repertoire_Python\module_digitaltwin"
sys.path.append(path) #pour le tester il faut juste mettre le chemin exacte pour trouver le module en local chez vous.
from module_digitaltwin import classe_seniors, classe_routes, classe_simulation, classe_fatigue
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import seaborn as sns
import numpy as np

def main():
    
    #Instanciation des diverses classes
    ## Permet de definir tous les parametres pour la simulation; classe a modifier si l'om veut modifier les valeurs de simulation
    simulation=classe_simulation.Simulation()
    
    ## Defini les parametres du senior
    senior=classe_seniors.Seniors(age=simulation.age, longueur_des_pas=simulation.longeur_des_pas, duree_des_pas=simulation.duree_des_pas, stock_energy_inital=simulation.stock_energy_inital, maximal_power=simulation.maximal_power, mass=simulation.mass)
    
    ## Defini les parametres de la route
    parcours=classe_routes.Routes(D_max=simulation.D_max, pente_des_pas=simulation.pente_des_pas)
    
    ##Calcule de la vitesse de chaque pas
    vitesse_des_pas=senior.calculer_vitesse_des_pas(D_max=simulation.D_max)
    
    ## Definition des parametres de la fatigue
    fatigue=classe_fatigue.Fatigue(matrice_de_transition=simulation.matrice_de_transition)
    coeff_fatigue=simulation.coeff_vitesse_par_fatigue

    # Definition de variable pour pouvoir stocker les quantites calculees
    energie_cinetique_des_pas=[]
    energie_gravitaionnelle_des_pas=[]
    energie_depensee_des_pas=[]
    stock_energie_evolution=[]
    vitesse_corrected=[]
    
    #Definition de l'etat de départ de la personne 
    etat_actuel=0
    etat_evolution_fatigue=[]
    
    
    for index_d in range(simulation.D_max):
        vitesse=vitesse_des_pas[index_d]
        vitesse_corrigee=vitesse*coeff_fatigue[etat_actuel]
        vitesse_corrected.append(vitesse_corrigee)

        energie_cinetique_du_pas=senior.calculer_energie_cinetique_du_pas(vitesse_corrigee)
        energie_cinetique_des_pas.append(energie_cinetique_du_pas)

        energie_gravitaionnelle_du_pas=senior.calculer_energie_gravitationnelle_du_pas(index_d=index_d, pente_du_pas=simulation.pente_des_pas[index_d])
        energie_gravitaionnelle_des_pas.append(energie_gravitaionnelle_du_pas)

        energie_depensee_du_pas=senior.calculer_energie_depensee_du_pas(energie_cinetique_du_pas=energie_cinetique_du_pas, energie_gravitationelle_du_pas=energie_gravitaionnelle_du_pas,pente_du_pas=simulation.pente_des_pas[index_d])
        energie_depensee_des_pas.append(energie_depensee_du_pas)

        if not senior.feasible_actions(stock_energy=senior.stock_energy_inital, Eg=energie_gravitaionnelle_du_pas):
            print("not enough energy")
            break
        stock_energie_evolution.append(senior.stock_energy_inital)
        energies_restante=senior.state_transition(f=energie_depensee_du_pas, stock_energy=senior.stock_energy_inital)
        senior.stock_energy_inital=energies_restante

        etat_evolution_fatigue.append(etat_actuel)
        #mise à jour de l'état de fa tigue 
        etat_actuel=fatigue.mise_a_jour_fatigue(etat_actuel)

        
        
    




    # Plot
    #  Données
    vitesse = vitesse_des_pas       
    E_restant = stock_energie_evolution
    energie_depensee = energie_depensee_des_pas
    
    ## Construire parcours
    
    altitude_parcours=parcours.construire_parcours(pente_des_pas=simulation.pente_des_pas, longueur_des_pas=simulation.longeur_des_pas,D_max=simulation.D_max, altitude=[1000])
    


    plt.figure(figsize=(8, 6))
    sns.heatmap(fatigue.matrice_de_transition, annot=True, cmap="Blues", fmt=".2f")
    plt.xlabel("État cible")
    plt.ylabel("État actuel")
    plt.title("Matrice de transition de la fatigue")
    plt.show()





    counts = np.bincount(etat_evolution_fatigue, minlength=5)
    plt.bar(range(5), counts, color="turquoise")
    plt.xlabel("État de fatigue")
    plt.ylabel("Nombre de visites")
    plt.title("Nombre de pas passés dans chaque état de fatigue")
    plt.show()

    # Création de quatre sous-graphes
    fig, (ax1, ax2, ax3, ax4, ax5, ax6) = plt.subplots(6, 1, figsize=(10, 8), sharex=True)
    fig.suptitle("Évolution synchronisée des données")

    # Subplot 1 : Énergie restante
    ax3.set_xlim(0, len(E_restant))
    ax3.set_ylim(0, max(E_restant) + 10)
    ax3.set_ylabel("Énergie restante (J)")
    line2, = ax3.plot([], [], label='Énergie restante', color='green')
    ax3.legend()

    # Subplot 2 : Énergie dépensée
    ax2.set_xlim(0, len(E_restant))
    ax2.set_ylim(0, max(energie_depensee) + 100)
    ax2.set_ylabel("Énergie dépensée (J)")
    line3, = ax2.plot([], [], label='Énergie dépensée', color='red')
    ax2.legend()

    # Subplot 3 : Altitude
    ax1.set_xlim(0, len(E_restant))
    ax1.set_ylim(min(altitude_parcours), max(altitude_parcours) + 10)
    ax1.set_ylabel("Parcours réalisé")
    line4, = ax1.plot([], [], label='Altitude', color='orange')
    ax1.legend()

    # Subplot 4 : Vitesse
    ax4.set_xlim(0, len(E_restant))
    ax4.set_ylim(0, max(vitesse) + 1)
    ax4.set_xlabel("Pas")
    ax4.set_ylabel("Vitesse (m/s)")
    line1, = ax4.plot([], [], label='Vitesse', color='blue')
    ax4.legend()

    
    # Subplot 5 : Vitesse impactée par la fatigue
    ax5.set_xlim(0, len(E_restant))
    ax5.set_ylim(0, max(vitesse) + 1)
    ax5.set_xlabel("Pas")
    ax5.set_ylabel("Vitesse  (m/s)")
    line5, = ax5.plot([], [], label='Vitesse impactée par la fatigue', color='pink')
    ax5.legend()
    

    # Subplot 5 : évolution de la fatigue fatigue
    ax6.set_xlim(0, len(E_restant))
    ax6.set_ylim(0, 4)
    ax6.set_xlabel("Pas")
    ax6.set_ylabel("Evol Fatigue")
    line6, = ax6.plot([], [],  color='navy')
    



    # Données animées
    xdata, ydata1, ydata2, ydata3, ydata4, ydata5,ydata6 = [], [], [], [], [],[],[]

    # Fonction d'initialisation
    def init():
        line1.set_data([], [])
        line2.set_data([], [])
        line3.set_data([], [])
        line4.set_data([], [])
        line5.set_data([], [])
        line6.set_data([], [])
        return line1, line2, line3, line4,line5, line6

    # Fonction de mise à jour
    def update(frame):
        xdata.append(frame)
        ydata1.append(vitesse[frame])
        ydata2.append(E_restant[frame])
        ydata3.append(energie_depensee[frame])
        ydata4.append(altitude_parcours[frame])
        ydata5.append(vitesse_corrected[frame])
        ydata6.append(etat_evolution_fatigue[frame])

        line1.set_data(xdata, ydata1)
        line2.set_data(xdata, ydata2)
        line3.set_data(xdata, ydata3)
        line4.set_data(xdata, ydata4)
        line5.set_data(xdata, ydata5)
        line6.set_data(xdata, ydata6)

        return line1, line2, line3, line4, line5, line6

    # Animation
    ani = animation.FuncAnimation(
        fig, update, frames=len(E_restant),
        init_func=init, blit=True, interval=2, repeat=False
    )

    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    plt.show()










if __name__=="__main__":
    main()
