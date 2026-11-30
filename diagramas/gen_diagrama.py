import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse

W, H = 16, 9.6
fig, ax = plt.subplots(figsize=(W, H), dpi=150)
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
fig.patch.set_facecolor("white")

AZUL, VERDE, NAR, GRIS, MOR, ROJO = "#1f4e79", "#2e7d32", "#c55a11", "#555555", "#6a1b9a", "#b71c1c"

def zona(x, y, w, h, txt, color, derecha=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.25",
                                fc=color, ec="none", alpha=0.07))
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.25",
                                fc="none", ec=color, lw=1.2, ls="--"))
    if derecha:
        ax.text(x + w - 0.2, y + h - 0.32, txt, fontsize=12, fontweight="bold", color=color, va="center", ha="right")
    else:
        ax.text(x + 0.2, y + h - 0.32, txt, fontsize=12, fontweight="bold", color=color, va="center")

def caja(x, y, w, h, titulo, sub, color):
    ax.add_patch(FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc="white", ec=color, lw=2))
    ax.text(x, y + 0.14, titulo, ha="center", va="center", fontsize=11, fontweight="bold", color=color)
    ax.text(x, y - 0.2, sub, ha="center", va="center", fontsize=8.5, color=GRIS)

def nube(x, y, w, h, txt, color):
    ax.add_patch(Ellipse((x, y), w, h, fc="white", ec=color, lw=2))
    ax.text(x, y, txt, ha="center", va="center", fontsize=9.5, fontweight="bold", color=color)

def enlace(p1, p2, color="#333333", ls="-", lw=1.8):
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=color, ls=ls, lw=lw, zorder=0)

def etiqueta(x, y, txt, color="#222222", ha="center", size=8.5):
    ax.text(x, y, txt, ha=ha, va="center", fontsize=size, color=color,
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.95))

ax.text(W/2, H - 0.35, "L1 — VPN IPsec sitio a sitio (IKEv2) entre dos FortiGate",
        ha="center", fontsize=16, fontweight="bold", color="#111111")
ax.text(W/2, H - 0.8, "Jose Gabriel Feliz Maria · Matrícula 2025-0742 · Seguridad de Redes ITLA",
        ha="center", fontsize=11.5, color=GRIS)

zona(0.3, 0.35, 6.0, 6.35, "SEDE A — Usuarios", AZUL)
zona(9.7, 0.35, 6.0, 6.35, "SEDE B — Servidor", VERDE, derecha=True)
zona(6.5, 0.35, 3.0, 6.35, "ISP", NAR)

# Nodos
FA, FB, ISP = (3.6, 4.6), (12.4, 4.6), (8.0, 4.0)
SW, PC, SRV = (3.6, 2.55), (1.55, 1.15), (12.4, 1.55)
GES, INET = (8.0, 7.55), (8.0, 1.55)

caja(*FA, 2.5, 0.85, "FGT-A-20250742", "FortiGate 7.0 · GUI", AZUL)
caja(*FB, 2.5, 0.85, "FGT-B-20250742", "FortiGate 7.0 · GUI", VERDE)
caja(*ISP, 2.3, 0.85, "ISP-20250742", "Cisco IOL router", NAR)
caja(*SW, 2.4, 0.85, "SW-A-20250742", "Cisco IOL L2", AZUL)
caja(*PC, 2.3, 0.85, "PC-USUARIO", "Windows · DHCP", AZUL)
caja(*SRV, 2.4, 0.85, "SRV-WEB (Kali)", "Servidor web HTTPS", VERDE)
nube(*GES, 4.6, 0.75, "Cloud0 (pnet0 · VMnet0) — Gestión e Internet\n192.168.182.0/24", MOR)
nube(*INET, 2.0, 0.75, "Internet\n(vía Cloud0)", NAR)

# Enlaces WAN
enlace((FA[0] + 1.25, FA[1]), (ISP[0] - 1.15, ISP[1] + 0.2))
etiqueta(5.45, 4.12, "port2  25.7.42.2/30", AZUL)
etiqueta(6.95, 4.62, "e0/0  25.7.42.1", NAR)
enlace((FB[0] - 1.25, FB[1]), (ISP[0] + 1.15, ISP[1] + 0.2))
etiqueta(10.55, 4.12, "port2  25.7.42.6/30", VERDE)
etiqueta(9.05, 4.62, "e0/1  25.7.42.5", NAR)

# Gestión
enlace((FA[0], FA[1] + 0.43), (GES[0] - 2.25, GES[1] - 0.05), MOR, ":")
etiqueta(3.95, 5.75, "port1  192.168.182.51", MOR)
enlace((FB[0], FB[1] + 0.43), (GES[0] + 2.25, GES[1] - 0.05), MOR, ":")
etiqueta(12.05, 5.75, "port1  192.168.182.52", MOR)
enlace((ISP[0], ISP[1] + 0.43), (GES[0], GES[1] - 0.38), MOR, ":")
etiqueta(8.0, 6.75, "e0/2  DHCP · NAT (PAT)", MOR)
enlace((ISP[0], ISP[1] - 0.43), (INET[0], INET[1] + 0.38), NAR, "--")

# LAN sede A
enlace((FA[0], FA[1] - 0.43), (SW[0], SW[1] + 0.43))
etiqueta(3.6, 3.58, "port3 troncal ↔ e0/0  (VLAN 10, 99)", AZUL, size=8)
enlace((SW[0] - 0.6, SW[1] - 0.43), (PC[0] + 0.3, PC[1] + 0.43))
etiqueta(2.45, 1.95, "e0/1 ↔ Cloud2 (pnet2 · VMnet3)", AZUL, size=8)
ax.text(3.0, 1.05, "VLAN 10 USUARIOS  10.7.42.0/26\nGW .1 · DHCP .10 – .50\n"
                   "VLAN 99 GESTIÓN  10.7.42.96/29\nFGT-A .97 · SW-A .98\n"
                   "e0/1 port-security · sin uso apagados",
        fontsize=8.0, color=AZUL, va="center", linespacing=1.35)

# LAN sede B
enlace((FB[0], FB[1] - 0.43), (SRV[0], SRV[1] + 0.43))
etiqueta(12.4, 3.15, "port3 ↔ Cloud1 (pnet1 · VMnet2)", VERDE, size=8)
ax.text(12.4, 0.75, "LAN SERVIDOR  10.7.42.64/28 · GW 10.7.42.65\nSRV-WEB 10.7.42.66 (HTTPS 443)",
        fontsize=8.3, color=VERDE, ha="center", va="center", linespacing=1.35)

# Túnel
TY = 5.32
ax.plot([FA[0] + 0.9, FA[0] + 0.9], [FA[1] + 0.43, TY], color=ROJO, lw=2.2, ls="--")
ax.plot([FB[0] - 0.9, FB[0] - 0.9], [FB[1] + 0.43, TY], color=ROJO, lw=2.2, ls="--")
ax.plot([FA[0] + 0.9, FB[0] - 0.9], [TY, TY], color=ROJO, lw=2.2, ls="--")
etiqueta(8.0, TY + 0.62, "Túnel IPsec IKEv2 · PSK · DES-SHA512 · DH 21\n10.7.42.0/26 ⇄ 10.7.42.64/28 · túnel 10.7.42.105 ⇄ .106\nSolo HTTPS y PING hacia 10.7.42.66 · resto bloqueado con log", ROJO, size=8.4)

plt.savefig("topologia_L1_20250742.png",
            bbox_inches="tight", facecolor="white")
