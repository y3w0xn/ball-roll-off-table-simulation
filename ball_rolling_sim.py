import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation

# --- 1. Receiving initial angular velocity input from the user ---
try:
    print("="*50)
    print(" [Paper-based] Physics Simulation of a Ball Rolling Off a Table (Position & Angular Velocity)")
    print(" - Low speed example (Paper Fig. 3): 8.65 rad/s")
    print(" - High speed examples (Paper Fig. 4): 24.2 ~ 30.0 rad/s")
    print("="*50)
    omega_i = float(input("Please enter the ball's initial angular velocity (rad/s).: "))
except ValueError:
    print("Since a valid number was not entered, it is set to the default value of 8.65 rad/s.")
    omega_i = 8.65

# --- 2. Physical constants and environment settings ---
g = 9.81          # acceleration of gravity (m/s^2)
R = 0.0125        # radius of the ball (m) - 2.5cm diameter reflection [cite: 150]
h_table = 1.0     # table height (m)
x_edge = 0.0      # table edge position (m)

v_i = omega_i * R # horizontal initial velocity
threshold = 28.0  # Critical angular velocity (rad/s) based on the paper where the kick phenomenon occurs [cite: 203]

# Animation time axis data generation
t_max = 0.45
frames = 120
t_series = np.linspace(0, t_max, frames)

# ---3. Calculation of trajectory and angular velocity data based on input conditions ---
# 1) Calculation of actual data (position and angular velocity)
if omega_i < threshold:
    has_kick = True
    v_actual = v_i * 1.35  # Reflection of increased horizontal speed due to kicking phenomenon
    # At low speed: Angular velocity increases as it leaves the table (reflecting the pattern in Fig. 3 of the paper)
    omega_actual_series = np.where(t_series < 0.15, omega_i, omega_i + (16.2 - omega_i) * (t_series - 0.15) / 0.15)
    omega_actual_series = np.clip(omega_actual_series, omega_i, 16.2) # Convergence near final angular velocity of 16.2 rad/s [cite: 169]
    has_kick = False
    v_actual = v_i
    # At high speeds: There is no kick phenomenon, so the angular velocity remains constant (reflecting the pattern in Fig. 4 of the paper)
    omega_actual_series = np.full_like(t_series, omega_i)

x_act_all = x_edge + v_actual * t_series
y_act_all = h_table - 0.5 * g * t_series**2

# Data restriction only until the moment it reaches the bottom (y=0).
land_idx = np.where(y_act_all <= 0)[0]
if len(land_idx) > 0:
    end_frame = land_idx[0] + 1
else:
    end_frame = frames

t_series = t_series[:end_frame]
x_act_all = x_act_all[:end_frame]
y_act_all = y_act_all[:end_frame]
omega_actual_series = omega_actual_series[:end_frame]

# 2) Theoretical predicted data at low speed (No kick)
if has_kick:
    x_the_all = x_edge + v_i * t_series
    y_the_all = h_table - 0.5 * g * t_series**2
    omega_theory_series = np.full_like(t_series, omega_i) # Theoretically, no change in angular velocity

# --- 4. Visualization graph and layout settings (1 row, 2 columns structure) ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

# [Left graph: Real-time location trajectory]
ax1.plot([-0.05, 0], [h_table, h_table], color='darkgray', linewidth=4, label='Table Top')
ax1.axhline(0, color='black', linewidth=2)
ax1.axvline(0, color='gray', linestyle=':', alpha=0.5)

if has_kick:
    line_theory, = ax1.plot([], [], 'k--', linewidth=1.5, label='Theoretical (No Kick)')
    line_actual, = ax1.plot([], [], 'r-', linewidth=2.5, label='Actual (With Kick)')
    ball, = ax1.plot([], [], 'o', color='darkorange', markersize=12, label='Rolling Ball')
    ax1.set_title(f'Ball Trajectory ($\omega_i$ = {omega_i} rad/s)\nKick Phenomenon Occurs')
else:
    line_actual, = ax1.plot([], [], 'b-', linewidth=2.5, label='Actual Path (No Kick)')
    ball, = ax1.plot([], [], 'o', color='darkorange', markersize=12, label='Rolling Ball')
    ax1.set_title(f'Ball Trajectory ($\omega_i$ = {omega_i} rad/s)\nNo Kick Phenomenon')

ax1.set_xlabel('Horizontal Distance (m)')
ax1.set_ylabel('Vertical Height (m)')
ax1.set_xlim(-0.03, max(0.3, x_act_all[-1] + 0.05))
ax1.set_ylim(-0.1, 1.2)
ax1.grid(True, alpha=0.3)
ax1.legend(loc='upper right')

# [Right graph: Real-time angular velocity change]
if has_kick:
    omega_line_theory, = ax2.plot([], [], 'k--', linewidth=1.5, label='Theoretical $\omega$ (Constant)')
    omega_line_actual, = ax2.plot([], [], 'r-', linewidth=2.5, label='Actual $\omega$ (Data Fit)')
    ax2.set_ylabel('Angular Velocity $\omega$ (rad/s)')
    ax2.set_ylim(0, 20)
else:
    omega_line_actual, = ax2.plot([], [], 'b-', linewidth=2.5, label='Actual $\omega$ (Constant)')
    ax2.set_ylabel('Angular Velocity $\omega$ (rad/s)')
    ax2.set_ylim(0, max(40, omega_i + 10))

ax2.set_title('Real-time Angular Velocity ($\omega$) Change')
ax2.set_xlabel('Time (s)')
ax2.set_xlim(0, t_series[-1] + 0.05)
ax2.grid(True, alpha=0.3)
ax2.legend(loc='lower right')

# --- 5. Real-time animation frame update function ---
def update(frame):
    # 1) Left position trajectory update
    x_act = x_act_all[:frame]
    y_act = y_act_all[:frame]
    line_actual.set_data(x_act, y_act)
    if len(x_act) > 0:
        ball.set_data([x_act[-1]], [y_act[-1]])
    
    # 2) Update the angular velocity graph on the right
    t_curr = t_series[:frame]
    w_act = omega_actual_series[:frame]
    omega_line_actual.set_data(t_curr, w_act)
    
    # Theoretical data lines are also updated at low speeds (kick occurrence).
    if has_kick:
        x_the = x_the_all[:frame]
        y_the = y_the_all[:frame]
        line_theory.set_data(x_the, y_the)
        
        w_the = omega_theory_series[:frame]
        omega_line_theory.set_data(t_curr, w_the)
        return line_actual, ball, line_theory, omega_line_actual, omega_line_theory
        
    return line_actual, ball, omega_line_actual

# animation driven
ani = animation.FuncAnimation(
    fig, update, frames=len(t_series)+1, interval=25, blit=True, repeat=False
)

plt.tight_layout()
plt.show()
