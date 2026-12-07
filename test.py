import matplotlib.pyplot as plt
import numpy as np
fig, ax=plt.subplots()
ln, = ax.plot(range(100), np.random.rand(100))
ln.set_color('red')
plt.ion()
plt.show()
for _ in range(100):
    ln.set_ydata(np.random.rand(100))
    fig.canvas.draw()
    fig.canvas.flush_events()