# first class : features_elderly
# second class : state_variables
# third class : route_variables


class FeaturesElderly:
    def __init__(self, imc, age, mass):
        self.imc = imc  # instance variable
        self.age = age
        self.mass = mass




class StateVariables:    
    def __init__(self, stock_energy_inital, maximal_power):
        self.stock_energy_inital = stock_energy_inital  # instance variable
        self.maximal_power=maximal_power


    
class RouteVariables:    
    def __init__(self, r_d, D):
        self.r_d = r_d  # instance variable
        self.D=D


class Senior():
    def __init__(self, features, state):
        self.features = features
        self.state = state
        self.objects = objects

    def afficher_infos(self):
        print(f"{self.features.age}, {self.features.imc} ans, {self.features.mass}")
        print(f"Energy reserve: {self.state.stock_energy}")

    def vitesse (self, d, t):
        v=d/t
        return v

    def cinetic_energy(self, v):
        Ec = 0.5*mass*(v)^2

        return Ec
    
    def gravitational_energy(self,d):
        Eg= mass*d*sin(alpha)
        return Eg

    def consumption_energy(self,Ec, Eg):
        f=Ec-Eg
        return f


    def state_transition(self,f):
        stock_energy-=-f
        return stock_energy

    def feasible_actions(self):
        if  stock_energy<Eg:
            print("no more enough energy")
            return False
        return True
