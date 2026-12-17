from abc import ABC, abstractmethod

class engine:
    def __init__(self, hp, fuel_type):
        self._hp = hp
        self._fuel_type = fuel_type
        self._is_running = False

    @property
    def engine_status(self):
        return (f'Hourse Power: {self._hp}, Fuel: {self._fuel_type}, Engine Started: {self._is_running}')

    def start(self):
        if self._is_running == False:
            self._is_running = True
            return (f'Hourse Power: {self._hp}, Fuel: {self._fuel_type}, Engine Started')
        else:
            return ("Engine has already started")
        
    def stop(self):
        if self._is_running == True:
            self._is_running = False
            return (f'Hourse Power: {self._hp}, Fuel: {self._fuel_type}, Engine Stoped')
        else:
                    return ("Engine has already stoped")

    @property
    def is_running(self):
        return self._is_running

    def __str__(self):
        return (f'Hourse Power: {self._hp}, Fuel: {self._fuel_type}')



class car(ABC): # Inherit from ABC (Abstract Base Class)

    def __init__(self, brand, model, engine):
        self.brand = brand
        self.model = model
        self.engine = engine
        self._speed = 0

    def drive(self):
        return self.engine.start()

    def park(self):
        return self.engine.stop()

    @property
    def speed(self):
        return self._speed

    @speed.setter
    def speed(self, value):
        # Enforces rule: speed can never go below 0
        if value < 0:
            self._speed = 0
        else:
            self._speed = value

    @abstractmethod
    def accelerate(self, increase):
        # 2. Pure contract: no implementation here, child classes MUST write it
        pass

    def de_accelerate (self, decrease):
        if self.engine.is_running == True:
            current_speed = self._speed
            self._speed = self._speed - decrease
            return (f"car de accelerated from {current_speed} to {self._speed}")
        else:
            return self.engine.engine_status
            

    def __str__(self):
        return(f"brand: {self.brand}, model: self.model")

    
class fuel_car(car):
    def __init__ (self, brand, model,engine, fuel_level = 100 ):
        super().__init__(brand, model,engine)
        self._fuel_level = fuel_level

    @property
    def fuel_level(self):
        return self._fuel_level

    def accelerate (self, increase):
        if self._fuel_level <= 0:
            return ('Low fuel')
        elif self.engine.is_running == True :
            current_speed = self._speed
            self._speed = self._speed + increase
            self._fuel_level -= 5
            return (f"car accelerated from {current_speed} to {self._speed}")
        else:
            return ('Turn on to Drive')
        
    def refuel(self):
        if self._speed <= 0:
           current_fuel = self._fuel_level
           self._fuel_level = 100
           return (f"refueld from {current_fuel} to {self._fuel_level}")
        else:
            return (f'Reduce speed from {self._speed} to 0 to Refuel')

    def status(self):
        return(f"speed: {self._speed}, Fuel: {self._fuel_level}")

class electric_car(car ):
    def __init__ (self, brand, model,engine, battery_level = 100 ):
        super().__init__(brand, model,engine)
        self._battery_level = battery_level

    @property
    def battery_level(self):
        return self._battery_level

    def accelerate (self, increase):
        if self._battery_level <= 0:
            return ('Low battery')
        elif self.engine.is_running == True :
            current_speed = self._speed
            self._speed = self._speed + increase
            self._battery_level -= 5
            return (f"car accelerated from {current_speed} to {self._speed}")
        else:
            return ('Turn on to Drive')
        
    def recharge(self):
            if self._speed <= 0:
               current_charge = self._battery_level
               self._battery_level = 100
               return (f"recharged from {current_charge} to {self._battery_level}")
            else:
                return (f'Reduce speed from {self._speed} to 0 to Refuel')
    
    def status(self):
            return(f"speed: {self._speed}, Battery: {self._battery_level}")
    
# car0 = car('generic', 'abcdefg', 100)
fuel_engine = engine(500,'Fuel')
electric_engine = engine(750,'Electric')
car1 = fuel_car('toyato', 'fortuner',fuel_engine, 100)
car2 = electric_car('honda', 'city',electric_engine, 100)



# print(car1)

# car1.fuel_level = 0

print(car1.accelerate(30))
print(car1.accelerate(30))
print(car1.accelerate(60))
print(car1.de_accelerate(10))

print(car1.refuel())
print(car1.status())
print(car1.de_accelerate(80))
print(car1.refuel())
print(car1.status())

print('car2')
print(car2.accelerate(50))
print(car2.de_accelerate(10))

print(car2.recharge())
print(car2.status())
print(car2.de_accelerate(40))
print(car2.recharge())
print(car2.status())