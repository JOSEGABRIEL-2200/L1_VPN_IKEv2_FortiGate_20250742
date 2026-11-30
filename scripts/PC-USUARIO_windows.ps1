netsh interface ipv4 set subinterface "VMware Network Adapter VMnet3" mtu=1400 store=persistent
ipconfig /renew "VMware Network Adapter VMnet3"
route -p add 10.7.42.64 mask 255.255.255.240 10.7.42.1
ipconfig
ping 10.7.42.1
ping 10.7.42.66
tracert -d 10.7.42.66
Test-NetConnection 10.7.42.66 -Port 443
Test-NetConnection 10.7.42.66 -Port 80
