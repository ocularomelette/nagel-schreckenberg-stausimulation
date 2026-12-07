import matplotlib.pyplot as plt
import numpy as np
from matplotlib.widgets import Slider, Button
# make interactive plots
# turn the interactive mode on
#plt.ion()


def visualize_field(f):
    fig, ax = plt.subplots(figsize=(f.dim_x+4, f.dim_y+6))
    ax.imshow(f.objects, cmap='gray', vmin=1, vmax=0)
    ax.set_title('Field Visualization')
    ax.set_xticks(np.arange(f.dim_x))
    ax.set_yticks(np.arange(f.dim_y))
    ax.set_xlabel('X Position')#
    ax.set_ylabel('Y Position')
    plt.ion()
    plt.show(block=True)
    return fig, ax

def update_field(f, ax):
    ax.clear()
    ax.imshow(f.objects, cmap='gray', vmin=0, vmax=1)
    ax.set_title('Field Visualization')
    ax.set_xticks(np.arange(f.dim_x))
    ax.set_yticks(np.arange(f.dim_y))
    ax.set_xlabel('X Position')
    ax.set_ylabel('Y Position')
    plt.draw()