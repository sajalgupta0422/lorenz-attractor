import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from scipy.integrate import odeint
from matplotlib.colors import LinearSegmentedColormap

# ------------------------- 1. PARAMETERS -------------------------
r, sig, b = 26.0, 3.0, 1.0
ti, tf, dt = 0.0, 100.0, 1e-3  
t_eval = np.arange(ti, tf, dt)
state0 = [0.0, 1.0, 0.0]

def lorenz_deriv(state, t):
    x, y, z = state
    return [sig * (y - x), x * (r - z) - y, x * y - b * z]

states = odeint(lorenz_deriv, state0, t_eval)
x_data, y_data, z_data = states.T

# ------------------------- 2. VISUAL SETUP (TIGHT CROP) -------------------------
# We use a square figure but aggressively remove all whitespace
fig = plt.figure(figsize=(5, 5), facecolor='#06080c', dpi=80)
ax = fig.add_subplot(111, projection='3d')
ax.set_facecolor('#06080c')
ax.set_axis_off()

# ELIMINATE BLACK MARGINS: Force the 3D plot to occupy the entire figure area
plt.subplots_adjust(left=0, right=1, bottom=0, top=1)

# TIGHT LIMITS: We reduce the padding to almost zero (0.5) so the wings hit the edges
pad = 0.5
ax.set_xlim3d([np.min(x_data)+pad, np.max(x_data)-pad])
ax.set_ylim3d([np.min(y_data)+pad, np.max(y_data)-pad])
ax.set_zlim3d([np.min(z_data)+pad, np.max(z_data)-pad])

# Ember Palette & Bloom
amber_colors = ["#441100", "#FF4500", "#FFD700", "#FFFFFF"]
cmap = LinearSegmentedColormap.from_list("ember", amber_colors, N=256)

line_aura, = ax.plot([], [], [], lw=4.5, alpha=0.1, color='#AA2200')
line_glow, = ax.plot([], [], [], lw=1.8, alpha=0.3, color='#FF4500')
line_main, = ax.plot([], [], [], lw=0.7, alpha=1.0, color='#FFFFFF')
scatter, = ax.plot([], [], [], "o", markersize=3, color="white")

# Cyan Equilibrium Points
x_crit = np.sqrt(b * (r - 1))
ax.scatter([x_crit, -x_crit], [x_crit, -x_crit], [r-1, r-1], 
           s=50, marker='x', color="cyan", lw=1.5, alpha=0.7)

# White Axis Triad (Slightly shortened to stay within the tight crop)
ax.quiver(0, 0, 0, 12, 0, 0, color='white', alpha=0.3, lw=1)
ax.quiver(0, 0, 0, 0, 12, 0, color='white', alpha=0.3, lw=1)
ax.quiver(0, 0, 0, 0, 0, 12, color='white', alpha=0.3, lw=1)

# ------------------------- 3. TIMING & LOGIC -------------------------
draw_f, tour_f, pause_f = 180, 90, 30 
total_frames = draw_f + tour_f + pause_f

# Speed Ramping
eq1, eq2 = np.array([x_crit, x_crit, r-1]), np.array([-x_crit, -x_crit, r-1])
dist = np.minimum(np.linalg.norm(states - eq1, axis=1), np.linalg.norm(states - eq2, axis=1))
anim_speed = np.power(dist, 1.1) + 5
cum_progress = np.cumsum(anim_speed)
idx_draw = np.interp(np.linspace(0, cum_progress[-1], draw_f), 
                         cum_progress, np.arange(len(t_eval))).astype(int)

def update(i):
    if i < draw_f:
        idx = idx_draw[i]
        step = 3
        for l in [line_main, line_glow, line_aura]:
            l.set_data(x_data[:idx:step], y_data[:idx:step])
            l.set_3d_properties(z_data[:idx:step])
        line_main.set_color(cmap(i/draw_f))
        scatter.set_data(x_data[idx:idx+1], y_data[idx:idx+1])
        scatter.set_3d_properties(z_data[idx:idx+1])
        ax.view_init(elev=20, azim=-45 + (i * 0.4))
    elif i < draw_f + tour_f:
        rel_i = i - draw_f
        if rel_i < 30: # ZX
            ax.view_init(elev=np.interp(rel_i, [0, 30], [20, 0]), 
                         azim=np.interp(rel_i, [0, 30], [-45+(draw_f*0.4), 0]))
        elif rel_i < 60: # ZY
            ax.view_init(elev=0, azim=np.interp(rel_i, [30, 60], [0, 90]))
        else: # XY (Butterfly)
            ax.view_init(elev=np.interp(rel_i, [60, 90], [0, 90]), 
                         azim=np.interp(rel_i, [60, 90], [90, 0]))
    else:
        ax.view_init(elev=90, azim=0) # Final Pause
    return line_main, scatter

# ------------------------- 4. RENDER -------------------------
ani = animation.FuncAnimation(fig, update, frames=total_frames, interval=50)
print("Saving Max-Zoom GitHub GIF...")
ani.save('lorenz_max_zoom.gif', writer='pillow', fps=20)
print("Done!")