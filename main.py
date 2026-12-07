from time import sleep

import numpy as np
import matplotlib.pyplot as plt
from itertools import product
from random import sample
from visualisation import visualize_field, update_field


# zunächst: feld erstellen; dimensionen

class field:
    def __init__(self, dim_x=20, dim_y=1):
        if dim_x < 1 or dim_y < 1:
            print("[ ERROR ] dimensions must be greater than 0")
            return
        self.dim_x=dim_x
        self.dim_y=dim_y
        self.objects=np.zeros((self.dim_y, self.dim_x))



class car:
    def __init__(self, x_pos=0, y_pos=0, v_0=10, v=0, v_max=10, p_t=0.1, size=1):
        self.v_0=v_0
        self.v=v
        self.v_max=v_max
        self.p_t=p_t
        self.x_pos=x_pos
        self.y_pos=y_pos
        # größe:später einbauen
        # self.size=size
    # handlung in einem zeitschritt
    def proceed(self, f):
        # falls belegt: bremsen (später überlegen)
        for i in range(self.v+1):
            if f.objects[self.y_pos, self.x_pos+i] == 1:
                # später überlegen, wie man die Geschwindigkeit v anpasst, wenn ein Hindernis in Sicht ist
                print( "[ INFO ] car at position ", self.x_pos, " sees an obstacle at position ", self.x_pos+i, " and brakes")
                self.v = 0
                break
        # ansonsten: beschleunigen, wenn möglich
        else:
            if self.v < self.v_max:
                self.v += 1
            self.x_pos += self.v


def init_field(f, num):
    if num > f.dim_x * f.dim_y:
        print("[ ERROR ] not enough free space. Check dimensions of field")
    else:
        for i in range(num):
            x, y = sample(list(product(range(f.dim_x), range(f.dim_y))), 1)[0]
            f.objects[y, x] = 1
        
if __name__ == "__main__":
    # plot should not close automatically
    # however, it does not work as expected, so the plot closes automatically after the script is finished
    plt.show()

    f=field(10, 1)
    print("Feld erstellt:")
    print(f.objects)
    init_field(f, 5)
    print("Feld initialisiert:")
    print(f.objects)
    fig, ax = visualize_field(f)
    print("Feld visualisiert")
    print("some_text")
    fig.show(block=True)

    #init_field(f, 5)
    #print("Feld erneut initialisiert:")
    #print(f.objects)
    #update_field(f, ax)
    #sleep(2)