import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from scipy.integrate import odeint
from matplotlib.colors import LinearSegmentedColormap

# ------------------------- 1. PARAMETERS & INTEGRATION -------------------------
r, sig, b = 26.0, 3.0, 1.0
ti, tf, dt = 0.0, 100.0, 1e-3  
t_eval = np.arange(ti, tf, dt)
state0 = [0.0, 1.0, 0.0]

def lorenz_deriv(state, t):
    x, y, z = state
    return [sig * (y - x), x * (r - z) - y, x * y - b * z]

print("Integrating...")
states = odeint(lorenz_deriv, state0, t_eval)
x, y, z = states.T

# ------------------------- 2. TIMING & FRAME LOGIC -------------------------
# Total: 50 seconds @ 60 FPS = 3000 frames
total_frames = 3000
int_frames = 2100  # 35s drawing
rot_frames = 600   # 10s tour
pause_frames = 300 # 5s pause

# Speed Ramping for Drawing Phase
x_crit = np.sqrt(b * (r - 1))
eq1, eq2 = np.array([x_crit, x_crit, r-1]), np.array([-x_crit, -x_crit, r-1])
dist = np.minimum(np.linalg.norm(states - eq1, axis=1), np.linalg.norm(states - eq2, axis=1))

anim_speed = np.power(dist, 1.1) + 5
cumulative_progress = np.cumsum(anim_speed)
idx_draw = np.interp(np.linspace(0, cumulative_progress[-1], int_frames), 
                     cumulative_progress, np.arange(len(t_eval))).astype(int)

# ------------------------- 3. VISUAL SETUP -------------------------
fig = plt.figure(figsize=(12, 12), facecolor='#06080c')
ax = fig.add_subplot(111, projection='3d')
ax.set_facecolor('#06080c')
ax.set_axis_off()

# DYNAMIC CROPPING
padding = 2
ax.set_xlim3d([np.min(x)-padding, np.max(x)+padding])
ax.set_ylim3d([np.min(y)-padding, np.max(y)+padding])
ax.set_zlim3d([np.min(z)-padding, np.max(z)+padding])

# AMBER PALETTE
amber_colors = ["#441100", "#FF4500", "#FFD700", "#FFFFFF"]
cmap = LinearSegmentedColormap.from_list("ember", amber_colors, N=256)

# BLOOM EFFECT: Layered Lines
# 1. Aura (Deep red, very thick, very faint)
line_aura, = ax.plot([], [], [], lw=7.0, alpha=0.1, color='#AA2200', zorder=8)
# 2. Glow (Orange, medium thickness, medium alpha)
line_glow, = ax.plot([], [], [], lw=2.5, alpha=0.3, color='#FF4500', zorder=9)
# 3. Core (White/Gold gradient, thin, opaque)
line_main, = ax.plot([], [], [], lw=0.8, alpha=1.0, color='#FFFFFF', zorder=10)

# The "Head" of the trajectory
scatter, = ax.plot([], [], [], "o", markersize=5, color="white", markeredgecolor="#FFD700")

# Equilibrium Points: Cyan as requested
ax.scatter([x_crit, -x_crit], [x_crit, -x_crit], [r-1, r-1], 
           s=120, marker='x', color="cyan", lw=2, alpha=0.8)

# Axis Triad
ax.quiver(0, 0, 0, 15, 0, 0, color='white', alpha=0.3, lw=1)
ax.quiver(0, 0, 0, 0, 15, 0, color='white', alpha=0.3, lw=1)
ax.quiver(0, 0, 0, 0, 0, 15, color='white', alpha=0.3, lw=1)
ax.text(17, 0, 0, "X", color='white', alpha=0.6)
ax.text(0, 17, 0, "Y", color='white', alpha=0.6)
ax.text(0, 0, 17, "Z", color='white', alpha=0.6)

# ------------------------- 4. ANIMATION LOGIC -------------------------
def update(i):
    # Decimation step for rendering speed (plot every 2nd point)
    step = 2 

    if i < int_frames:
        idx = idx_draw[i]
        for l in [line_main, line_glow, line_aura]:
            l.set_data(x[:idx:step], y[:idx:step])
            l.set_3d_properties(z[:idx:step])
        
        line_main.set_color(cmap(i / int_frames))
        scatter.set_data(x[idx:idx+1], y[idx:idx+1])
        scatter.set_3d_properties(z[idx:idx+1])
        ax.view_init(elev=20, azim=-45 + (i * 0.1))
    
    elif i < int_frames + rot_frames:
        # Full view established
        rel_i = i - int_frames
        current_azim = -45 + (int_frames * 0.1)
        
        if rel_i < 200:   # Tour to ZX (Side)
            ax.view_init(elev=np.interp(rel_i, [0, 200], [20, 0]), 
                         azim=np.interp(rel_i, [0, 200], [current_azim, 0]))
        elif rel_i < 400: # Tour to ZY (Front)
            ax.view_init(elev=0, azim=np.interp(rel_i, [200, 400], [0, 90]))
        else:             # Tour to XY (Top-Down Butterfly)
            ax.view_init(elev=np.interp(rel_i, [400, 600], [0, 90]), 
                         azim=np.interp(rel_i, [400, 600], [90, 0]))
            
    else:
        # Final Pause on Butterfly
        ax.view_init(elev=90, azim=0)

    return line_main, scatter

# ------------------------- 5. SAVE -------------------------
ani = animation.FuncAnimation(fig, update, frames=total_frames, interval=1000/60, blit=False)

print("Rendering high-quality Ember Lorenz (50s, 60FPS)...")
# Using a slightly lower bitrate to help rendering speed without sacrificing 'ember' glow
writer = animation.FFMpegWriter(fps=60, bitrate=4500)
ani.save('lorenz_amber_final.mp4', writer=writer)
print("Success!")