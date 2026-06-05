# How Balls Roll Off Tables - Physics Simulation

This project is a real-time 2D physics simulation implemented in Python, based on the theoretical and experimental findings of the paper **"How balls roll off tables"** published in the *American Journal of Physics* (2005).

## Key Features
- **Real-Time Animation:** Simultaneously visualizes the ball's trajectory as it falls from the table edge and its corresponding change in angular velocity ($\omega$) in real time.
- **In-App GUI Input (TextBox):** Allows users to directly input the initial angular velocity ($\omega_i$) on the screen to see how the physical behavior changes dynamically.
- **Velocity-Dependent Physics Branching:**
  - **Low Velocity ($\omega_i < 28\text{ rad/s}$):** Due to static and kinetic friction with the table corner, the ball undergoes a brief slipping phase where its angular velocity significantly increases, causing a horizontal **"Kick" phenomenon**.
  - **High Velocity ($\omega_i \ge 28\text{ rad/s}$):** The ball immediately leaves the edge without any "kick," maintaining a constant initial angular velocity and performing pure projectile motion.

## Requirements & Installation
To run this simulation, you need Python installed along with `numpy` and `matplotlib`. You can install the required packages using pip:

```bash
pip install numpy matplotlib
