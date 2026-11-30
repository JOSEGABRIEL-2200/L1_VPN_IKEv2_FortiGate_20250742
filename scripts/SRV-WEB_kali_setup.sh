#!/bin/bash
nmcli con add type ethernet ifname eth1 con-name l1-srv ipv4.method manual ipv4.addresses 10.7.42.66/28 ipv4.gateway 10.7.42.65 ipv4.dns 8.8.8.8 ipv6.method disabled 802-3-ethernet.mtu 1400
nmcli dev disconnect eth0
nmcli con up l1-srv
a2dissite '*'
a2ensite 000-default default-ssl
a2enmod ssl
tee /var/www/html/index.html > /dev/null <<'HTML'
<!doctype html><html lang="es"><head><meta charset="utf-8"><title>SRV-WEB Sede B</title>
<style>body{font-family:sans-serif;margin:40px;background:#f4f7fb}h1{color:#2e7d32}div{background:#fff;padding:20px;border-radius:8px;max-width:640px}</style></head>
<body><div><h1>Servidor Web HTTPS - Sede B</h1>
<p><b>L1:</b> VPN IPsec sitio a sitio (IKEv2) entre dos FortiGate</p>
<p><b>Servidor:</b> SRV-WEB 10.7.42.66 &middot; <b>Red:</b> 10.7.42.64/28 &middot; <b>Gateway:</b> FGT-B 10.7.42.65</p>
<p>Solo accesible desde la sede A a traves del tunel VPN (HTTPS y PING).</p>
<p>Jose Gabriel Feliz Maria &middot; Matricula 2025-0742</p></div></body></html>
HTML
systemctl restart apache2
