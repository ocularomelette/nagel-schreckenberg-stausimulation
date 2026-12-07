import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button

class NagelSchreckenbergSim:
    def __init__(self, L=100, N=25, vmax=5, p=0.3, save_hist: bool = True, max_steps: int = None, density_pos =0, seed=None):
        self.L = L
        self.N = N
        self.vmax = vmax
        self.p = p
        self.save_hist = save_hist
        self.max_steps = max_steps
        self.density_pos = density_pos
        self.seed = seed
        self.reset()

    def reset(self):
        if self.seed is not None:
            np.random.seed(self.seed)
        if self.N > self.L:
            self.N = self.L

        # Zähler/Historie zurücksetzen
        self.pos_hist=[]
        self.vel_hist=[]
        self.slowdowns = []
        self.meanvel_hist = []
        self.num_steps = 0
        self.density_hist = []
        self.occupancy =0

        # Zufällige Verteilung der N Fahrzeuge auf der Straße der Länge L
        self.positions = np.sort(np.random.choice(self.L, self.N, replace=False))
        # Initialisierung der Geschwindigkeiten
        self.velocities = np.random.randint(0, min(2, self.vmax + 1), size=self.N)
        if self.save_hist:
            self.pos_hist.append(self.positions.copy())
            self.vel_hist.append(self.velocities.copy())
            self.meanvel_hist.append(self.average_velocity())

    def step(self):
        print(f"Zeitschritt {self.num_steps}: Positionen: {self.positions}, Geschwindigkeiten: {self.velocities}, Durchschnittsgeschwindigkeit: {self.average_velocity():.2f}")
        if self.N == 0:
            return

        self.num_steps += 1
        
        if self.max_steps is not None and self.num_steps >= self.max_steps:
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
        if self.save_hist:
            self.slowdowns.append(rand_mask)
        vel[rand_mask] = np.maximum(vel[rand_mask] - 1, 0)

        # 4. Bewegung: x = x + v (mod L)
        pos = (pos + vel) % self.L

        # Ursprüngliche Reihenfolge wiederherstellen
        inv_sort = np.argsort(sort_idx)
        self.positions = pos[inv_sort]
        self.velocities = vel[inv_sort]
        
        self.occupancy += 1 if self.density_pos in self.positions else 0
        print(f"Occupancy at position {self.density_pos}: {self.occupancy} (Density: {self.occupancy / self.num_steps if self.num_steps > 0 else 0:.2f})")
        if self.save_hist:
            self.pos_hist.append(self.positions.copy())
            self.vel_hist.append(self.velocities.copy())
            self.meanvel_hist.append(self.average_velocity())
            self.density_hist.append(self.occupancy / self.num_steps if self.num_steps > 0 else 0)

    def run(self, steps):
        self.reset()
        for _ in range(steps):
            self.step()
        self.slowdowns.append(np.zeros(self.N, dtype=bool))
        

    def get_history(self):
        return np.array(self.pos_hist), np.array(self.vel_hist), np.array(self.slowdowns), np.array(self.meanvel_hist), np.array(self.density_hist)


    def average_velocity(self):
        if self.N == 0:
            return 0.0
        return np.mean(self.velocities)


def plot_traffic_flow(positions, velocities, meanvels, densities, density_pos, L, N, vmax, p):

    timesteps=len(positions)
    h= timesteps*8/max(timesteps, 8)
    w= L*16/max(L, 16)
    fig, ax=plt.subplots(1,3,figsize= (w, h))
    text=f"Parameter: L = {L} | N = {N} | vmax = {vmax} | p = {p} | rho (N/L) = {N/L:.2f}"
    fig.suptitle(f"Nagel-Schreckenberg-Modell: Historie über {timesteps-1} Zeitschritte", fontsize=14, fontweight='bold')
    fig.text(0.5, 0.9, text, fontsize=12, ha='center')
    fig.tight_layout(pad=4.0)
    matrix = np.zeros((timesteps, L))
    for t in range(timesteps):
        for pos, vel in zip(positions[t], velocities[t]):
            matrix[t, int(pos)] = vel + 1  # 1 bis 6 für colormap (0 = leer)
    slowdown_matrix = np.zeros((timesteps, L))
    for t in range(timesteps):
        for pos, slowed in zip(positions[t], slowdown_hist[t]):
            if slowed:
                slowdown_matrix[t, int(pos)] = 1  # Markiere Fahrzeuge, die getrödelt haben
    cmap = plt.cm.plasma
    cmap.set_under('lightgray')
    im=ax[0].imshow(matrix, cmap=cmap, vmin=0.5, vmax=6, aspect='auto', interpolation='nearest', origin='upper')

    ax[0].plot(np.where(slowdown_matrix == 1)[1], np.where(slowdown_matrix == 1)[0], 'ro', markersize=3, marker='x', label='Trödelnde Fahrzeuge')
    cbar = plt.colorbar(im, ticks=np.arange(1, 7), ax=ax[0])

    ax[0].set_xlabel("Position auf der Straße (Zellen)") 
    ax[0].set_ylabel("Zeitschritte")
    ax[0].set_title("Verkehrsfluss")

    ax[1].plot(meanvels, color='blue', marker='o', markersize=3, label='Durchschnittsgeschwindigkeit')
    ax[1].set_xlabel("Zeitschritte")
    ax[1].set_yticks(np.arange(0, vmax + 1, 1))
    ax[1].grid(True, which='both', linestyle='--', linewidth=0.5)
    ax[1].set_ylabel("Durchschnittsgeschwindigkeit")
    ax[1].set_title("Durchschnittsgeschwindigkeit")
    ax[1].legend()

    ax[2].plot(densities, color='green', marker='o', markersize=3, label='Dichte')
    ax[2].set_xlabel("Zeitschritte")
    ax[2].set_ylabel("Dichte")
    ax[2].set_ylim(0, 1)
    ax[2].set_title(f"Dichtehistorie an Position {density_pos}")
    ax[2].grid(True, which='both', linestyle='--', linewidth=0.5)
    ax[2].legend()

    plt.show()





def live_plot(sim):
    fig, ax = plt.subplots(figsize=(10, 6))
    plt.subplots_adjust(left=0.1, bottom=0.35)

    # Gitter-Repräsentation für das Plotten (3 Zeilen für bessere Sichtbarkeit)
    grid_data = np.zeros((3  , sim.L))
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

    is_running = False

    def update_plot():
        update_grid()
        im.set_data(grid_data)
        ax.set_title(f"Anzahl Fahrzeuge: {sim.N}, Vmax: {sim.vmax}, Trödelwahrscheinlichkeit p: {sim.p:.2f}", fontsize=12)
        fig.canvas.draw_idle()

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
    plt.show()

if __name__ == '__main__':
    # Simulation initialisieren
    sim = NagelSchreckenbergSim(L=50, N=8, vmax=5, p=0.3, density_pos=25, save_hist=True, seed=42)
    sim.run(steps=100)
    pos_hist, vel_hist, slowdown_hist, meanvel_hist, density_hist = sim.get_history()
    plot_traffic_flow(pos_hist, vel_hist, meanvel_hist, density_hist, sim.density_pos, sim.L, sim.N, sim.vmax, sim.p)
    # plot_density(density_hist, sim.L, sim.N, sim.vmax, sim.p)
    #live_plot(sim)
