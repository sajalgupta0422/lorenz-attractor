import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from scipy.integrate import odeint
from matplotlib.colors import LinearSegmentedColormap
from mpi4py import MPI

# ------------------------- 1. MPI SETUP -------------------------
comm = MPI.COMM_WORLD
rank = comm.Get_rank()

# ------------------------- 2. PARAMETERS -------------------------
r, sig, b = 26.0, 3.0, 1.0
ti, tf, dt = 0.0, 100.0, 1e-3  # Optimized for speed - you can try reducing/increasing dt to see effects of changing time step
t_eval = np.arange(ti, tf, dt)
state0 = [0.0, 1.0, 0.0]

def lorenz_deriv(state, t):
    x, y, z = state
    return [sig * (y - x), x * (r - z) - y, x * y - b * z]

# ------------------------- 3. PARALLEL DATA GENERATION -------------------------
if rank == 0:
    print(f"Rank {rank}: Integrating...")
    states = odeint(lorenz_deriv, state0, t_eval)
else:
    # Perturbed state for Rank 1+ to demonstrate chaos sensitivity
    state_perturbed = [0.0, 1.0 + (rank * 1e-7), 0.0]
    states = odeint(lorenz_deriv, state_perturbed, t_eval)

all_states = comm.gather(states, root=0)

if rank == 0:
    data = all_states[0].T
    x_data, y_data, z_data = data
    
    # ------------------------- 4. VISUAL SETUP -------------------------
    fig = plt.figure(figsize=(12, 12), facecolor='#06080c')
    ax = fig.add_subplot(111, projection='3d')
    ax.set_facecolor('#06080c')
    ax.set_axis_off()

    # Dynamic Tight Crop
    pad = 2
    ax.set_xlim3d([np.min(x_data)-pad, np.max(x_data)+pad])
    ax.set_ylim3d([np.min(y_data)-pad, np.max(y_data)+pad])
    ax.set_zlim3d([np.min(z_data)-pad, np.max(z_data)+pad])

    # Ember Glow Palette
    glow_colors = ["#441100", "#FF4500", "#FFD700", "#FFFFFF"]
    cmap = LinearSegmentedColormap.from_list("ember", glow_colors, N=256)

    # Layered Bloom Effect
    line_aura, = ax.plot([], [], [], lw=5.0, alpha=0.1, color='#AA2200', zorder=8)
    line_glow, = ax.plot([], [], [], lw=2.0, alpha=0.3, color='#FF4500', zorder=9)
    line_main, = ax.plot([], [], [], lw=0.8, alpha=1.0, color='#FFFFFF', zorder=10)
    scatter, = ax.plot([], [], [], "o", markersize=4, color="white", markeredgecolor="#FFCC00")

    # Cyan Equilibrium Points
    x_crit = np.sqrt(b * (r - 1))
    ax.scatter([x_crit, -x_crit], [x_crit, -x_crit], [r-1, r-1], 
               s=100, marker='x', color="cyan", lw=2, alpha=0.8)

    # ------------------------- 5. TIMING LOGIC -------------------------
    draw_f, tour_f, pause_f = 2100, 600, 300
    total_frames = draw_f + tour_f + pause_f
    
    # Speed Ramping for Drawing
    eq1 = np.array([x_crit, x_crit, r-1])
    eq2 = np.array([-x_crit, -x_crit, r-1])
    dist = np.minimum(np.linalg.norm(all_states[0] - eq1, axis=1), 
                      np.linalg.norm(all_states[0] - eq2, axis=1))
    anim_speed = np.power(dist, 1.1) + 5
    cum_progress = np.cumsum(anim_speed)
    idx_draw = np.interp(np.linspace(0, cum_progress[-1], draw_f), 
                         cum_progress, np.arange(len(t_eval))).astype(int)

    def update(i):
        if i < draw_f:
            idx = idx_draw[i]
            # Plotting decimation: only plot every 2nd point to speed up render
            step = 2 
            for l in [line_main, line_glow, line_aura]:
                l.set_data(x_data[:idx:step], y_data[:idx:step])
                l.set_3d_properties(z_data[:idx:step])
            line_main.set_color(cmap(i/draw_f))
            scatter.set_data(x_data[idx:idx+1], y_data[idx:idx+1])
            scatter.set_3d_properties(z_data[idx:idx+1])
            ax.view_init(elev=20, azim=-45 + (i * 0.1))

        elif i < draw_f + tour_f:
            rel_i = i - draw_f
            current_azim = -45 + (draw_f * 0.1)
            if rel_i < 200:   # To ZX Side
                ax.view_init(elev=np.interp(rel_i, [0, 200], [20, 0]), 
                             azim=np.interp(rel_i, [0, 200], [current_azim, 0]))
            elif rel_i < 400: # To ZY Front
                ax.view_init(elev=0, azim=np.interp(rel_i, [200, 400], [0, 90]))
            else:             # To XY Top-Down
                ax.view_init(elev=np.interp(rel_i, [400, 600], [0, 90]), 
                             azim=np.interp(rel_i, [400, 600], [90, 0]))
        else:
            ax.view_init(elev=90, azim=0) # Final Pause

        return line_main, scatter

    # ------------------------- 6. RENDER -------------------------
    print(f"Rendering {total_frames} frames...")
    ani = animation.FuncAnimation(fig, update, frames=total_frames, interval=1000/60)
    writer = animation.FFMpegWriter(fps=60, bitrate=4000)
    ani.save('lorenz_cinematic_optimized.mp4', writer=writer)
    print("Done!")