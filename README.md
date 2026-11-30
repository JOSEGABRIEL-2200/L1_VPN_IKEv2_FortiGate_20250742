# L1 — VPN IPsec sitio a sitio (IKEv2) entre dos FortiGate

**Jose Gabriel Feliz Maria · Matrícula: 2025-0742**
**Seguridad de Redes · ITLA**

---

## 🎥 Video demostrativo

[![Ver el video en YouTube](https://img.youtube.com/vi/NRI_vJr9x7Y/hqdefault.jpg)](https://youtu.be/NRI_vJr9x7Y)

**▶️ [Ver demostración en YouTube](https://youtu.be/NRI_vJr9x7Y)**

En el video se muestran la fecha y la hora del sistema, el rostro y la voz del autor, y la demostración en vivo de que se cumple cada objetivo del laboratorio.

---

## 📋 Tabla de contenido

1. [Propósito del laboratorio](#1-propósito-del-laboratorio)
2. [Topología](#2-topología)
3. [Direccionamiento IP](#3-direccionamiento-ip)
4. [Objetivo 1 — Direccionamiento y conectividad base](#4-objetivo-1--direccionamiento-y-conectividad-base)
5. [Objetivo 2 — LAN y salida a Internet](#5-objetivo-2--lan-y-salida-a-internet)
6. [Objetivo 3 — Túnel IPsec IKEv2](#6-objetivo-3--túnel-ipsec-ikev2)
7. [Objetivo 4 — Dependencia del túnel](#7-objetivo-4--dependencia-del-túnel)
8. [Objetivo 5 — Políticas de mínimo privilegio](#8-objetivo-5--políticas-de-mínimo-privilegio)
9. [Archivos de configuración y scripts](#9-archivos-de-configuración-y-scripts)
10. [Estructura del repositorio](#10-estructura-del-repositorio)
11. [Notas del laboratorio](#11-notas-del-laboratorio)

---

## 1. Propósito del laboratorio

Dos sedes de una empresa deben comunicarse a través de Internet sin exponer su servidor. La **sede A** tiene a los usuarios y la **sede B** tiene un servidor web HTTPS. Entre ellas solo hay un proveedor de Internet (ISP) que no conoce las redes privadas de la empresa.

La solución es un **túnel VPN IPsec sitio a sitio con IKEv2** entre los dos FortiGate:

- Los usuarios de la sede A llegan al servidor **solo a través del túnel**. Si el túnel cae, el acceso se corta.
- Por el túnel solo pasan **HTTPS y ping** hacia el servidor. Cualquier otro servicio se bloquea y queda registrado en los logs.
- Cada sede sigue saliendo a Internet por su propio FortiGate, con NAT hacia el ISP.

Toda la configuración y la demostración de los FortiGate se hicieron por **interfaz gráfica (GUI)**.

---

## 2. Topología

![Diagrama de la topología](diagramas/topologia_L1_20250742.png)

Topología montada en PNETLab:

![Topología en PNETLab](imagenes/01_topologia_pnetlab.png)

| Equipo | Rol |
|---|---|
| **FGT-A-20250742** | FortiGate 7.0 de la sede A: gateway y DHCP de la VLAN 10, NAT hacia el ISP y extremo A de la VPN |
| **FGT-B-20250742** | FortiGate 7.0 de la sede B: gateway del servidor, NAT hacia el ISP y extremo B de la VPN |
| **ISP-20250742** | Router Cisco IOL que entrega las IP públicas y la salida a Internet. No tiene rutas hacia las redes privadas |
| **SW-A-20250742** | Switch Cisco IOL L2 de la sede A: VLAN 10 de usuarios, VLAN 99 de gestión y port-security |
| **PC-USUARIO** | Equipo Windows de la sede A, conectado al switch por la nube `PC` (VMnet3) y con IP por DHCP |
| **SRV-WEB** | Kali Linux con Apache por HTTPS en la sede B, conectado por la nube `KALI-SERVER` (VMnet2) |
| **NAT-INTERNET** | Nube de gestión de los FortiGate y de salida a Internet del ISP |

---

## 3. Direccionamiento IP

El direccionamiento privado se basa en la matrícula **2025-0742** (`10.7.42.0/24`), y las IP públicas del ISP en `25.7.42.0/29`.

| Red | Subred | Gateway | Uso |
|---|---|---|---|
| Usuarios sede A (VLAN 10) | `10.7.42.0/26` | `10.7.42.1` (FGT-A) | DHCP `10.7.42.10 – 10.7.42.50` |
| Servidor sede B | `10.7.42.64/28` | `10.7.42.65` (FGT-B) | SRV-WEB `10.7.42.66` |
| Gestión del switch (VLAN 99) | `10.7.42.96/29` | `10.7.42.97` (FGT-A) | SW-A `10.7.42.98` |
| Interfaces del túnel | `10.7.42.105` ⇄ `10.7.42.106` | — | VPN_A_B ⇄ VPN_B_A |
| WAN FGT-A ↔ ISP | `25.7.42.0/30` | `25.7.42.1` (ISP) | FGT-A `25.7.42.2` |
| WAN FGT-B ↔ ISP | `25.7.42.4/30` | `25.7.42.5` (ISP) | FGT-B `25.7.42.6` |
| Gestión / Internet del ISP | `192.168.182.0/24` | DHCP | FGT-A `.51`, FGT-B `.52`, ISP e0/2 por DHCP |

| Equipo | Interfaz | IP |
|---|---|---|
| FGT-A-20250742 | port1 (MGMT) | `192.168.182.51/24` |
| FGT-A-20250742 | port2 (WAN_ISP) | `25.7.42.2/30` |
| FGT-A-20250742 | port3 (TRUNK_SW) → VLAN10_USUARIOS | `10.7.42.1/26` |
| FGT-A-20250742 | port3 (TRUNK_SW) → VLAN99_GESTION | `10.7.42.97/29` |
| FGT-A-20250742 | VPN_A_B | `10.7.42.105/32` |
| FGT-B-20250742 | port1 (MGMT) | `192.168.182.52/24` |
| FGT-B-20250742 | port2 (WAN_ISP) | `25.7.42.6/30` |
| FGT-B-20250742 | port3 (LAN_SERVIDOR) | `10.7.42.65/28` |
| FGT-B-20250742 | VPN_B_A | `10.7.42.106/32` |
| ISP-20250742 | e0/0 · e0/1 · e0/2 | `25.7.42.1/30` · `25.7.42.5/30` · DHCP |
| SW-A-20250742 | Vlan99 | `10.7.42.98/29` |
| PC-USUARIO | VMware Network Adapter VMnet3 | DHCP (`10.7.42.10/26`) |
| SRV-WEB | eth1 | `10.7.42.66/28` |

---

## 4. Objetivo 1 — Direccionamiento y conectividad base

Cada equipo de red tiene un hostname con la matrícula: `FGT-A-20250742`, `FGT-B-20250742`, `ISP-20250742` y `SW-A-20250742`. La topología de PNETLab muestra el nombre y la matrícula del autor.

**PC-USUARIO**: recibe `10.7.42.10/26` por DHCP y llega a su gateway.

![DHCP y ping al gateway desde el PC](imagenes/02_pc_dhcp_ping_gateway.png)

**SW-A**: la interfaz de gestión `Vlan99` llega a su gateway en el FGT-A. Los puertos sin uso aparecen apagados.

![Interfaces y ping de gestión del switch](imagenes/03_sw_interfaces_ping_gestion.png)

**ISP**: interfaces hacia los dos FortiGate, salida a Internet por e0/2 y ping a 8.8.8.8.

![Interfaces, rutas e Internet del ISP](imagenes/04_isp_interfaces_rutas_internet.png)

---

## 5. Objetivo 2 — LAN y salida a Internet

### Switch SW-A

- **VLAN 10 (USUARIOS)** en `e0/1`, el puerto del PC, en modo acceso con `portfast` y `bpduguard`.
- **Port-security** en `e0/1`: máximo 2 MAC, aprendidas con `sticky`, y violación en modo `restrict`.
- **Troncal** `e0/0` hacia el port3 del FGT-A con las VLAN 10 y 99, y VLAN nativa 999 sin uso.
- **Puertos sin uso** (`e0/2`, `e0/3` y `e1/0 – e1/3`) en la VLAN 999 y apagados.

![VLAN y port-security](imagenes/05_sw_vlan_portsecurity.png)

### DHCP en el FGT-A

La interfaz `VLAN10_USUARIOS` (`10.7.42.1/26`) entrega direcciones del rango `10.7.42.10 – 10.7.42.50`, con el FGT-A como gateway y `8.8.8.8` como DNS.

![Interfaz VLAN 10 con DHCP](imagenes/06_fgt_a_vlan10_dhcp.png)

![Cliente DHCP](imagenes/07_fgt_a_dhcp_clientes.png)

### Ruta por defecto y NAT en los dos FortiGate

| FortiGate | Ruta por defecto | Política de Internet | NAT | Log |
|---|---|---|---|---|
| FGT-A | `0.0.0.0/0` → `25.7.42.1` (port2) | `USUARIOS_A_INTERNET`: VLAN10_USUARIOS → port2 | Outgoing Interface Address | All Sessions |
| FGT-B | `0.0.0.0/0` → `25.7.42.5` (port2) | `SERVIDOR_B_INTERNET`: port3 → port2 | Outgoing Interface Address | All Sessions |

![Rutas del FGT-A](imagenes/08_fgt_a_rutas.png)

![Rutas del FGT-B](imagenes/09_fgt_b_rutas.png)

![Políticas del FGT-A](imagenes/10_fgt_a_politicas.png)

![Políticas del FGT-B](imagenes/11_fgt_b_politicas.png)

### El ISP no conoce las redes privadas

La tabla de rutas del ISP solo tiene sus redes conectadas (`25.7.42.0/30`, `25.7.42.4/30` y la de salida) y la ruta por defecto. **No hay ninguna ruta hacia `10.7.42.x`**: las redes privadas de una sede solo se alcanzan desde la otra a través del túnel. La captura está en el objetivo 1.

### Salida a Internet de cada sede

**Sede A**: ping a 8.8.8.8 desde la IP del PC en la VLAN 10.

![Salida a Internet de la sede A](imagenes/12_pc_salida_internet.png)

**Sede B**: ping a 8.8.8.8 y consulta HTTPS desde el servidor.

![Salida a Internet de la sede B](imagenes/13_srv_salida_internet.png)

---

## 6. Objetivo 3 — Túnel IPsec IKEv2

**VPN → IPsec Tunnels → Create New → IPsec Tunnel → Custom**

| Parámetro | FGT-A | FGT-B |
|---|---|---|
| Nombre | `VPN_A_B` | `VPN_B_A` |
| Remote Gateway | `25.7.42.6` | `25.7.42.2` |
| Interfaz | port2 (WAN_ISP) | port2 (WAN_ISP) |
| Autenticación | Pre-shared Key | Pre-shared Key (la misma) |
| **Versión IKE** | **2** | **2** |
| NAT Traversal | Deshabilitado | Deshabilitado |
| Fase 1 | **DES + SHA512**, grupo DH **21**, 86400 s | Igual |
| Fase 2 | **DES + SHA512**, PFS grupo **21**, replay detection, auto-negotiate, 43200 s | Igual |
| Selectores | `10.7.42.0/26` ⇄ `10.7.42.64/28` | `10.7.42.64/28` ⇄ `10.7.42.0/26` |
| IP del túnel | `10.7.42.105` (remota `.106`) | `10.7.42.106` (remota `.105`) |

**El cifrado más fuerte que permite la licencia.** Los FortiGate usan la licencia de evaluación de FortiOS 7.0, que es de cifrado bajo: en las propuestas solo aparece **DES** como algoritmo de cifrado. Por eso se eligió la combinación más fuerte disponible:

- **DES** como cifrado, el único que ofrece la licencia.
- **SHA512** como integridad, el hash más fuerte de la lista.
- **Grupo Diffie-Hellman 21** (ECP de 521 bits), el más fuerte que se ofrece, también como PFS en la fase 2.

Con una licencia completa se usaría AES-256 con el mismo SHA512 y el mismo grupo 21.

![Fase 1 con IKEv2, DES-SHA512 y DH 21](imagenes/14_fgt_a_vpn_fase1_ikev2.png)

![Fase 2 con PFS y auto-negotiate](imagenes/15_fgt_a_vpn_fase2.png)

**Túnel activo y contadores de tráfico** (Dashboard → Network → IPsec): fase 1 y fase 2 arriba en los dos extremos, con bytes de entrada y salida.

![Túnel arriba en el FGT-A](imagenes/16_fgt_a_tunel_up_contadores.png)

![Túnel arriba en el FGT-B](imagenes/17_fgt_b_tunel_up_contadores.png)

---

## 7. Objetivo 4 — Dependencia del túnel

Los usuarios solo llegan al servidor si el túnel está activo. Lo garantizan tres cosas:

1. **Ruta hacia la red remota por el túnel** y una **ruta blackhole** a la misma red con distancia administrativa **254**. Si el túnel cae, la ruta del túnel se desactiva, queda la blackhole y el FortiGate descarta el tráfico en vez de mandarlo al ISP.
2. **El ISP no tiene rutas hacia `10.7.42.x`**, así que tampoco hay otro camino.
3. **El FGT-B no publica el servidor** (no hay VIP ni reenvío de puertos): desde Internet no se puede llegar a `10.7.42.66`.

| FortiGate | Ruta por el túnel | Blackhole (distancia 254) |
|---|---|---|
| FGT-A | `10.7.42.64/28` → VPN_A_B | `10.7.42.64/28` |
| FGT-B | `10.7.42.0/26` → VPN_B_A | `10.7.42.0/26` |

**Con el túnel arriba**, el PC abre `https://10.7.42.66`:

![HTTPS al servidor por la VPN](imagenes/18_pc_https_servidor.png)

El `tracert` llega en tres saltos: el FGT-A (`10.7.42.1`), el FGT-B por el túnel (`10.7.42.106`) y el servidor. No pasa por el ISP.

![Traceroute con el túnel arriba](imagenes/19_pc_tracert_tunel_arriba.png)

**Con el túnel abajo** (interfaz `VPN_A_B` deshabilitada en el FGT-A), el FGT-A responde *Red de destino inaccesible*: la ruta del túnel queda inactiva, la única ruta hacia `10.7.42.64/28` es la blackhole y el tráfico se descarta. El ping, el `tracert` y la página HTTPS fallan, y al habilitar la interfaz otra vez el acceso regresa.

![Falla con el túnel abajo](imagenes/20_pc_falla_tunel_abajo.png)

---

## 8. Objetivo 5 — Políticas de mínimo privilegio

Objetos de dirección creados en los dos FortiGate:

| Nombre | Subred |
|---|---|
| `RED_USUARIOS_A` | `10.7.42.0/26` |
| `RED_SERVIDOR_B` | `10.7.42.64/28` |
| `SRV_WEB_B` | `10.7.42.66/32` |

Políticas del túnel, en orden:

| FortiGate | Política | Origen → Destino | Servicio | Acción | Log |
|---|---|---|---|---|---|
| FGT-A | `VPN_USUARIOS_A_SRV` | VLAN10_USUARIOS → VPN_A_B · `RED_USUARIOS_A` → `SRV_WEB_B` | **HTTPS, PING** | ACCEPT, sin NAT | All Sessions |
| FGT-A | `VPN_BLOQUEO_RESTO` | VLAN10_USUARIOS → VPN_A_B · `RED_USUARIOS_A` → `RED_SERVIDOR_B` | ALL | **DENY** | Violation Traffic |
| FGT-B | `VPN_USUARIOS_A_SRV` | VPN_B_A → port3 · `RED_USUARIOS_A` → `SRV_WEB_B` | **HTTPS, PING** | ACCEPT, sin NAT | All Sessions |
| FGT-B | `VPN_BLOQUEO_RESTO` | VPN_B_A → port3 · all → all | ALL | **DENY** | Violation Traffic |

Las dos políticas se aplican en los dos extremos: aunque el FGT-A dejara pasar algo de más, el FGT-B solo acepta HTTPS y ping hacia el servidor.

**Servicio permitido y servicio bloqueado.** El servidor escucha en el puerto 443 (HTTPS) y también en el 80 (HTTP). Desde el PC, el 443 conecta y el 80 no: lo bloquea el firewall, no el servidor.

![443 permitido y 80 bloqueado](imagenes/21_pc_443_permitido_80_bloqueado.png)

**Log del bloqueo** (Log & Report → Forward Traffic): `10.7.42.10 → 10.7.42.66`, puerto **80/HTTP**, acción **Deny: policy violation** por la política `VPN_BLOQUEO_RESTO`.

![Log del tráfico HTTP bloqueado](imagenes/22_fgt_a_log_bloqueo_http.png)

En el log se ven juntos los accesos aceptados por `VPN_USUARIOS_A_SRV` y los bloqueados por `VPN_BLOQUEO_RESTO`.

![Log del tráfico por la VPN](imagenes/23_fgt_a_log_trafico_vpn.png)

---

## 9. Archivos de configuración y scripts

| Archivo | Equipo |
|---|---|
| [`configs/FGT-A-20250742.conf`](configs/FGT-A-20250742.conf) | Backup completo del FGT-A (System → Configuration → Backup) |
| [`configs/FGT-B-20250742.conf`](configs/FGT-B-20250742.conf) | Backup completo del FGT-B |
| [`configs/ISP-20250742_running-config.txt`](configs/ISP-20250742_running-config.txt) | Running-config del router ISP |
| [`configs/SW-A-20250742_running-config.txt`](configs/SW-A-20250742_running-config.txt) | Running-config del switch SW-A |

En los backups de los FortiGate se reemplazaron por `<REDACTADO>` la llave precompartida de la VPN, los hashes de las contraseñas y las llaves privadas de los certificados, porque el repositorio es público.

| Script | Uso |
|---|---|
| [`scripts/ISP-20250742_config.txt`](scripts/ISP-20250742_config.txt) | Configuración del ISP pegada por consola |
| [`scripts/SW-A-20250742_config.txt`](scripts/SW-A-20250742_config.txt) | Configuración del switch pegada por consola |
| [`scripts/SRV-WEB_kali_setup.sh`](scripts/SRV-WEB_kali_setup.sh) | Red y servidor Apache HTTPS del Kali |
| [`scripts/PC-USUARIO_windows.ps1`](scripts/PC-USUARIO_windows.ps1) | Ajustes del adaptador del PC y pruebas |
| [`diagramas/gen_diagrama.py`](diagramas/gen_diagrama.py) | Genera el diagrama de la topología |

---

## 10. Estructura del repositorio

```
L1_VPN_IKEv2_FortiGate_20250742/
├── README.md
├── configs/        Configuración de cada equipo de red
├── diagramas/      Diagrama de la topología
├── imagenes/       Capturas que evidencian cada objetivo
└── scripts/        Configuraciones y comandos usados
```

---

## 11. Notas del laboratorio

- **Licencia de evaluación de FortiGate VM 7.0:** limita la VM a 1 vCPU y 2 GB de RAM, solo permite cifrado bajo (DES) y deshabilita HTTPS para la administración. Por eso la GUI se usó por HTTP, y solo desde la red de gestión (`port1`), que está separada del tráfico de producción.
- **Acceso inicial:** en un FortiGate nuevo, el único paso por consola fue habilitar HTTP en `port1` para abrir la GUI. El resto de la configuración se hizo por GUI.
- **PC de usuarios:** es el equipo Windows del autor, conectado a la sede A por el adaptador de VMware VMnet3. Recibe su IP del DHCP del FGT-A. Tiene una ruta hacia `10.7.42.64/28` por `10.7.42.1`, para que el tráfico hacia el servidor salga por la sede A y no por su conexión normal a Internet.
- **MTU:** en los adaptadores conectados al laboratorio (PC y servidor) se usó MTU 1400, porque la red virtual entre VMware y PNETLab no transporta bien los paquetes de 1500 bytes.
