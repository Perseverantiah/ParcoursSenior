# first class : features_elderly
# second class : state_variables
# third class : route_variables

import numpy as np


class FeaturesElderly:
    def __init__(self, age, mass):
        self.age = age
        self.mass = mass

class StateVariables:    
    def __init__(self, stock_energy_inital, maximal_power):
        self.stock_energy_inital = stock_energy_inital 
        self.maximal_power=maximal_power


    
class RouteVariables:    
    def __init__(self, r_d, D):
        self.r_d = r_d  # pente
        self.D=D          #Distance Totale


class SeniorWalking():
    def __init__(self, features, state, route):
        self.features = features
        self.state = state
        self.route = route
        

    def print_infos(self):
        print(f"{self.features.age}, {self.features.mass}")
        print(f"Energy reserve: {self.state.stock_energy_initial}")

    def vitesse (self, d, t):
        return d/t if t!=0 else 0

    def cinetic_energy(self, v):
        Ec = 0.5*self.features.mass*(v)**2
        return Ec
    
    def gravitational_energy(self,d,r_d):
        Eg= self.features.mass*d*np.sin(r_d)
        return Eg

    def determine_choix(r_d, v):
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
        stock_energy-=f
        return stock_energy

    def feasible_actions(self,stock_energy, Eg):
        if  stock_energy<Eg:
            print("no more enough energy")
            return False
        return True





def main():
    feature=FeaturesElderly(age=85, mass=75)
    state=StateVariables(stock_energy_inital=50000, maximal_power=30)


    D=500

    t_d={d : 1.2+0.01*d for d in range (1,D+1)}
    r_d={d : 2+0.01*d  for d in range (1, D+1)}
    route=RouteVariables(r_d=r_d, D=500)


    seniorwalking=SeniorWalking(features=feature, state=state, route=route)

    save_stock_energy=[] # This variable saves each calculated remaining energy value 
    


    for i,d in enumerate(range (1,D+1)):
        t=t_d[d]
        r=r_d[d]
        v=seniorwalking.vitesse(d=d,t=t)
        Ec=seniorwalking.cinetic_energy(v=v)
        Eg=seniorwalking.gravitational_energy(d,r_d=r)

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
