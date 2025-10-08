import matplotlib.pyplot as plt
import numpy as np

# Segments (longueur en m, angle en degrés)
segments = [
    (100, 0),
    (250, 3),
    (250, 7),
    (250, -3),
    (350, -7),
    (200, 0)
]

x = [0]
y = [1000]


for dist, angle in segments:
    dx = dist
    dy = dist * np.tan(np.radians(angle))  # pente en degrés
    x.append(x[-1] + dx)
    y.append(y[-1] + dy)

# Tracé
plt.figure(figsize=(14,5))
plt.plot(x, y, color="royalblue", linewidth=2.5, label="Profil du parcours")
plt.scatter(x, y, color="darkorange", s=60, edgecolors="black", zorder=5)

plt.title("Profil du parcours", fontsize=16, fontweight="bold")
plt.xlabel("Distance (m)", fontsize=12)
plt.ylabel("Altitude (m)", fontsize=12)
plt.grid(True, linestyle="--", alpha=0.5)
plt.legend()


x_range = max(x) - min(x)
y_range = max(y) - min(y)
ratio = x_range / (y_range * 5)  
plt.gca().set_aspect(ratio)

plt.tight_layout()
plt.show()
