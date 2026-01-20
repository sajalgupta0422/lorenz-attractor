![Lorenz Attractor Glow](lorenz_github_cropped.gif)

# Cinematic Chaos: The Lorenz Attractor in Ember Glow

A high-fidelity numerical simulation and visualization of the Lorenz System. This project transforms raw differential equations into a cinematic 60 FPS experience, featuring dynamic camera paths and a custom "Ember Glow" bloom effect.

## Features
- **High-Resolution Math**: Integrated with $dt=10^{-3}$ for perfectly smooth trajectories.
- **Cinematic Rendering**: A 50-second journey including a drawing phase, a three-plane cardinal tour (ZX, ZY, and XY), and a final "Butterfly" pause.
- **Visual FX**: Multi-layered line rendering to simulate light scattering and "glow" against a high-contrast dark background.
- **Adaptive Speed**: Physics-aware speed ramping that slows down near equilibrium points to highlight orbital stability.
- **MPI Parallelization**: The simulation code is parallelized using MPI to efficiently render the Lorenz attractor.

## 🛠️ Installation
1. Clone the repo:
   ```bash
   git clone https://github.com/sajalgupta0422/lorenz-attractor.git

2. Install requirements:
pip3 install -r requirements.txt

3. Run the simulation:
python3 lorenz_serial.py
mpirun -n 4 python3 lorenz_parallelized.py # for parallelized version

#### **The Equations that Broke the Universe**

At the heart of this visualization are three deceptively simple equations:

$$\frac{dx}{dt} = \sigma(y - x)$$
$$\frac{dy}{dt} = x(\rho - z) - y$$
$$\frac{dz}{dt} = xy - \beta z$$



**What is so interesting about them?**
In 1961, a meteorologist named Edward Lorenz was trying to predict the weather. He was using a computer that looked like a giant refrigerator and decided to save some time by rounding a number. Instead of typing **0.506127**, he typed **0.506**.

He went to get a cup of coffee, came back, and his entire "weather" world had changed. That tiny, 0.1% difference in the starting point led to a completely different outcome. This was the birth of **Chaos Theory**. These equations proved that you can have a system that is perfectly mathematical and "ordered," yet completely unpredictable.

**Why does it matter? (The "So What?" Factor)**
- **The 2-Week Wall:** Ever wonder why the weather app says it's going to be sunny in 10 days, but it pours rain? That’s Lorenz’s fault. Because of the "Butterfly Effect" (a butterfly flapping its wings in Brazil causing a tornado in Texas), we can theoretically never predict the weather perfectly beyond about two weeks.
- **The Beauty of the "Attractor":** Look at the animation. Even though the path never repeats itself and never crosses its own tail, it stays within those two "wings." It’s an **ordered mess**. 
- **Beyond Weather:** These dynamics show up in everything: the rhythm of your heartbeat, the way lasers work, the fluctuations of the stock market, and even the way social trends go viral. 


Lorenz Attractor is a humble reminder from the universe: **"You aren't in control."** It shows us that even in total chaos, there is a hidden, beautiful structure. We study this not just to predict the future, but to understand the elegant limits of what can be known.

