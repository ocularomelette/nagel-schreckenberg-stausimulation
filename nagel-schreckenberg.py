import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button

class NagelSchreckenbergSim:
    def __init__(self, L=100, N=25, vmax=5, p=0.3):
        self.L = L
        self.N = N
        self.vmax = vmax
        self.p = p
        self.reset()

    def reset(self):
        if self.N > self.L:
            self.N = self.L
        # Zufällige Verteilung der N Fahrzeuge auf der Straße der Länge L
        self.positions = np.sort(np.random.choice(self.L, self.N, replace=False))
        # Initialisierung der Geschwindigkeiten
        self.velocities = np.random.randint(0, min(2, self.vmax + 1), size=self.N)

    def step(self):
        if self.N == 0:
            return
        
        # Fahrzeuge nach Position sortieren (für periodische Randbedingungen)
        sort_idx = np.argsort(self.positions)
        pos = self.positions[sort_idx]
        vel = self.velocities[sort_idx]

        # Abstand zum Vordermann berechnen (mit periodischem Rand)
        next_pos = np.roll(pos, -1)
        d = (next_pos - pos - 1) % self.L
        d[d < 0] = self.L - 1

        # 1. Beschleunigung: v = min(v + 1, vmax)
        vel = np.minimum(vel + 1, self.vmax)
        

        # 2. Abbremsen (Vermeidung von Kollisionen): v = min(v, d)
        vel = np.minimum(vel, d)

        # 3. Trödeln/Randomisierung: mit Wahrscheinlichkeit p verringert sich v um 1
        rand_mask = np.random.rand(self.N) < self.p
        vel[rand_mask] = np.maximum(vel[rand_mask] - 1, 0)

        # 4. Bewegung: x = x + v (mod L)
        pos = (pos + vel) % self.L

        # Ursprüngliche Reihenfolge wiederherstellen
        inv_sort = np.argsort(sort_idx)
        self.positions = pos[inv_sort]
        self.velocities = vel[inv_sort]


# Simulation initialisieren
sim = NagelSchreckenbergSim(L=50, N=10, vmax=5, p=0.3)

fig, ax = plt.subplots(figsize=(10, 6))
plt.subplots_adjust(left=0.1, bottom=0.35)

# Gitter-Repräsentation für das Plotten (3 Zeilen für bessere Sichtbarkeit)
grid_data = np.zeros((3  , sim.L))

# bitte füge mir einen slider für die animationsgeschwindigkeit ein, und zeige das gitter aus zellen mit dünnen linien an
ax_slider_speed = plt.axes([0.5, 0.10, 0.4, 0.03])
slider_speed = Slider(ax_slider_speed, 'Animationsgeschwindigkeit', 0.01, 1.0, valinit=0.1, valstep=0.01)

def update_grid():
    grid_data.fill(0)
    for pos, vel in zip(sim.positions, sim.velocities):
        grid_data[:, int(pos)] = vel + 1  # 1 bis 6 für colormap (0 = leer)

update_grid()

cmap = plt.cm.plasma
cmap.set_under('lightgray') # Leere Straßenabschnitte in Hellgrau


im = ax.imshow(grid_data, cmap=cmap, vmin=0.5, vmax=6, aspect='auto', interpolation='nearest', origin='lower')
ax.set_yticks([])
ax.set_xlabel("Strassenposition (Zellen)", fontsize=11)
ax.set_title(f"Nagel-Schreckenberg-Modell ({sim.L} Zellen)", fontsize=14, fontweight='bold')


ax.set_xticks(np.arange(-0.5, sim.L, 1), minor=True)  # Feine Ticks für jede einzelne Zelle

# Gitterlinien für Minor-Ticks (Zellgrenzen) einblenden
ax.grid(which='minor', color='white', linestyle='-', linewidth=0.5)


cbar = fig.colorbar(im, ax=ax, orientation='horizontal', pad=0.18, shrink=0.8)
cbar.set_ticks(np.arange(1, 7))
cbar.set_ticklabels(['v=0', 'v=1', 'v=2', 'v=3', 'v=4', 'v=5'])
cbar.set_label("Geschwindigkeit", fontsize=11)

is_running = False

def update_plot():
    update_grid()
    im.set_data(grid_data)
    ax.set_title(f"Anzahl Fahrzeuge: {sim.N}, Vmax: {sim.vmax}, Trödelwahrscheinlichkeit p: {sim.p:.2f}", fontsize=12)
    fig.canvas.draw_idle()

# UI-Elemente (Buttons und Regler)
ax_play = plt.axes([0.1, 0.20, 0.12, 0.075])
ax_reset = plt.axes([0.25, 0.20, 0.12, 0.075])

btn_play = Button(ax_play, 'Start / Pause', color='lightblue', hovercolor='skyblue')
btn_reset = Button(ax_reset, 'Restart', color='lightcoral', hovercolor='salmon')

ax_slider_n = plt.axes([0.5, 0.25, 0.4, 0.03])
ax_slider_vmax = plt.axes([0.5, 0.20, 0.4, 0.03])
ax_slider_p = plt.axes([0.5, 0.15, 0.4, 0.03])

slider_n = Slider(ax_slider_n, 'Fahrzeuge (N)', 5, sim.L, valinit=sim.N, valstep=1)
slider_vmax = Slider(ax_slider_vmax, 'Max. V (vmax)', 1, 5, valinit=sim.vmax, valstep=1)
slider_p = Slider(ax_slider_p, 'Trödel-Prob. (p)', 0.0, 1.0, valinit=sim.p, valstep=0.05)

def on_play(event):
    global is_running
    is_running = not is_running
    btn_play.label.set_text('Pause' if is_running else 'Start')
    while is_running:
        sim.step()
        update_plot()
        plt.pause(1-slider_speed.val)

def on_reset(event):
    global is_running
    is_running = False
    btn_play.label.set_text('Start')
    sim.reset()
    update_plot()

def update_n(val):
    sim.N = int(val)
    sim.reset()
    update_plot()

def update_vmax(val):
    sim.vmax = int(val)
    sim.velocities = np.minimum(sim.velocities, sim.vmax)
    update_plot()

def update_p(val):
    sim.p = float(val)

btn_play.on_clicked(on_play)
btn_reset.on_clicked(on_reset)
slider_n.on_changed(update_n)
slider_p.on_changed(update_p)
slider_vmax.on_changed(update_vmax)

if __name__ == '__main__':
    plt.show()