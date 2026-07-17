# Setup and Lab structure step by step

## prepare host

```
sudo apt update && sudo apt upgrade -y
sudo apt install qemu-kvm libvirt-daemon-system libvirt-clients bridge-utils virt-manager virtinst cloud-image-utils -y
sudo systemctl enable libvirtd
sudo systemctl start libvirtd
sudo kvm-ok
sudo usermod -aG libvirt $(whoami)
sudo usermod -aG kvm $(whoami)
echo 'uri_default = "qemu:///system"' >> ~/.config/libvirt/libvirt.conf
sudo setfacl -m u:$USER:rwx /var/lib/libvirt/images
sudo reboot
```

## bootstrap

```
sudo ansible-playbook playbooks/bootstrap.yaml -i inventory -e @vars.yaml -vvvv
```

- downloads all necessary files (ISO, exes, installers, etc.)
- configure ssh


## set up pfsense (manual step)

```
wget httf://atxfiles.netgate.com/mirror/downloads/pfSense-CE-2.7.2-RELEASE-amd64.iso.gz 
sudo cp pfSense-CE-2.7.2-RELEASE-amd64.iso /var/lib/libvirt/boot/pfSense-CE-2.7.2-RELEASE-amd64.iso
```

```
VM_NAME="pfsense"
ISO_PATH="/var/lib/libvirt/boot/pfSense-CE-2.7.2-RELEASE-amd64.iso"
DISK_PATH="/var/lib/libvirt/images/${VM_NAME}.qcow2"
DISK_SIZE="20G"
RAM_MB=2048
VCPUS=2

sudo qemu-img create -f qcow2 "$DISK_PATH" "$DISK_SIZE"

sudo virt-install \
  --name "$VM_NAME" \
  --ram "$RAM_MB" \
  --vcpus "$VCPUS" \
  --os-variant=freebsd13.1 \
  --cdrom "$ISO_PATH" \
  --disk path="$DISK_PATH",format=qcow2,bus=virtio \
  --network network=default,model=virtio \
  --network network=lan,model=virtio \
  --network network=vlan1,model=virtio \
  --network network=vlan2,model=virtio \
  --network network=vlan3,model=virtio \
  --network network=vlan4,model=virtio \
  --network network=vlan5,model=virtio \
  --graphics vnc \
  --noautoconsole

sudo virsh start "$VM_NAME"
virt-viewer --connect qemu:///system "$VM_NAME"
```

- go through installer (see `docs/pfsense/vm_install` screenshots)
- set up credentials
  - `https://192.168.130.10`
  - `admin // pfadmin`


## configure pfsense 

- Apply XML configuration from `docs/pfsense/confi-pfSense.nest.lan-[...]`
- for comparison, see screenshots what configuration is expected `docs/pfsense/panel`


### pfsense configuration overview

```
- Intefaces:
	- WAN
		- vtnet0
		- IPv4 configuration dhcp
	- LAN
		- vtnet1
		- IPV4 static 192.168.130.10
	- VLAN1
		- vtnet2
		- IPv4 static 192.168.10.1
	- VLAN2
		- vtnet3
		- IPv4 static 192.168.20.1
	- VLAN3
		- vtnet4
		- IPv4 static 192.168.30.1
	- VLAN4
		- vtnet5
		- IPv4 static 192.168.40.1
	- VLAN5
		- vtnet6
		- IPv4 static 192.168.50.1
- Firewall - NAT - outound
	- allow localhost to WAN
	- allow VLAN1 to WAN
	- allow VLAN2 to WAN
	- allow VLAN3 to WAN
	- allow VLAN4 to WAN
	- allow VLAN5 to WAN
- Firewall - Rules
	- WAN
		- block source RFC 1918 networks
		- block source Reserved, Not assigned by IANA
	- LAN
		- allow to LAN port 22,80 (anti lockout rule)
		- allow source LAN subnets (default allow LAN to any rule)
	- VLAN1
		- allow VLAN1 subnets to VLAN1 address, port tcp/53, udp/53
		- allow VLAN1 subnets to VLAN1 address, udp/67, udp/68
		- allow VLAN1 subnets to public IPs (other than RFC1918)
		- allow VLAN1 subnets to wazuh.nest.lan (in VLAN2), tcp/1514, tcp/1515, udp/1514, udp/1515, tcp/8000, udp/8000 
	- VLAN2
		- allow VLAN2 subnets to VLAN2 address, port tcp/53, udp/53
		- allow VLAN2 subnets to VLAN2 address, udp/67, udp/68
		- allow VLAN2 subnets to public IPs (other than RFC1918)
	- VLAN3
		- allow VLAN3 subnets to VLAN3 address, port tcp/53, udp/53
		- allow VLAN3 subnets to VLAN3 address, udp/67, udp/68
		- allow VLAN3 subnets to public IPs (other than RFC1918)
		- allow VLAN3 subnets to wazuh.nest.lan (in VLAN2), tcp/1514, tcp/1515, udp/1514, udp/1515, tcp/8000, udp/8000 
	- VLAN4
		- allow VLAN4 subnets to VLAN4 address, port tcp/53, udp/53
		- allow VLAN4 subnets to VLAN4 address, udp/67, udp/68
		- allow VLAN4 subnets to public IPs (other than RFC1918)
		- allow VLAN4 subnets to wazuh.nest.lan (in VLAN2), tcp/1514, tcp/1515, udp/1514, udp/1515, tcp/8000, udp/8000 
	- VLAN5
		- allow VLAN5 subnets to VLAN5 address, port tcp/53, udp/53
		- allow VLAN5 subnets to VLAN5 address, udp/67, udp/68
		- allow VLAN5 subnets to public IPs (other than RFC1918)
		- allow VLAN5 subnets to wazuh.nest.lan (in VLAN2), tcp/1514, tcp/1515, udp/1514, udp/1515, tcp/8000, udp/8000 
- Services - DHCP Server
	- VLAN1
		- enable
		- address pool range: 192.168.10.100 - 192.168.10.200
	- VLAN2
		- enable
		- address pool range: 192.168.20.100 - 192.168.20.200
		- static mapping
			- mac 52:54:00:ae:66:fb, ip 192.168.20.10, name wazuh
	- VLAN3
		- enable
		- address pool range: 192.168.30.100 - 192.168.30.200
		- static mapping
			- mac 52:54:00:4e:c0:d0, ip 192.168.30.10, name web-01 
			- mac 52:54:00:81:f1:cb, ip 192.168.30.20, name k8s-01
			- mac 52:54:00:0c:7f:b1, ip 192.168.30.21, name k8s-02
	- VLAN4
		- enable
		- address pool range: 192.168.40.100 - 192.168.40.200
	- VLAN5
		- enable
		- address pool range: 192.168.50.100 - 192.168.50.200
- Services - DNS Resolver
	- enable
	- listen port 53
	- network interfaces: all
	- dns query forwarding: enable forwarding mode
	- dhcp registration: register dhcp leases in the dns resolver
	- Static DHCP: Register DHCP static mappings in the DNS Resolver
- Services - NTP
	- enable
	- all interfaces
	- time servers: 2.pfsense.pool.ntp.org, ...
- Services - Suricata
	- enable
	- intefaces: VLAN1, VLAN2, VLAN3, VLAN4, VLAN5
		- EVE logged info: DHCP, Flows, MQTT, Net flows, SNMP
	- blocking mode: disabled
```


### manual installation of wazuh agent on pfsense

install wazuh-agent:
```
nano /usr/local/etc/pkg/repos/pfSense.conf
FreeBSD: { enabled: yes }
nano /usr/local/etc/pkg/repos/FreeBSD.conf
FreeBSD: { enabled: yes }

pkg update
pkg search wazuh-agent
pkg install wazuh-agent-x.xx.x

nano /usr/local/etc/pkg/repos/pfSense.conf
FreeBSD: { enabled: yes }
nano /usr/local/etc/pkg/repos/FreeBSD.conf
FreeBSD: { enabled: yes }

pkg clean
pkg update

cp /etc/localtime /var/ossec/etc/


vi /var/ossec/etc/ossec.conf

  <client>
    <server>
      <address>wazuh.nest.lan</address>
      <port>1514</port>
      <protocol>tcp</protocol>
    </server>
    <config-profile>freebsd, freebsd14</config-profile>
    <crypto_method>aes</crypto_method>
  </client>

<localfile>
    <log_format>json</log_format>
    <location>/var/log/suricata/*/eve.json</location>
</localfile>

<localfile>
        <log_format>syslog</log_format>
        <location>/var/log/filter.log</location>
</localfile>


sysrc wazuh_agent_enable="YES"
ln -s /usr/local/etc/rc.d/wazuh-agent /usr/local/etc/rc.d/wazuh-agent.sh
service wazuh-agent start

echo '0 16 * * * find /var/ossec/logs/ossec/ -d 1 -mtime +30 -type d -exec rm -rf {} \; > /dev/null' > mycron.txt
crontab mycron.txt
rm mycron.txt

```



## commander
- this host is necessary to povit into other machines and vlans

```
sudo ansible-playbook playbooks/commander_provision.yaml -i inventory -e @vars.yaml -vvvv
sudo ansible-playbook playbooks/commander_configuration.yaml -i inventory -e @vars.yaml -vvvv
```

## SIEM: wazuh, velociraptor, elk
- sets up SIEM
- other machines will forward logs there 
- web interfaces
  - wazuh
    - `https://localhost:8821`
    - `kibanaserver // changeme`
  - velociraptor
    - `https://localhost:8822`
    - `admin // admin`
  - elk
  	- `http://localhost:8833`
  	- `elastic // changeme`

- create new index in Wazuh Dashboard:
	- index name: `wazuh-archive-*`
  - steps: https://documentation.wazuh.com/current/user-manual/wazuh-indexer/wazuh-indexer-indices.html#wazuh-archives-indices

```
sudo ansible-playbook playbooks/wazuh_provision.yaml -i inventory -e @vars.yaml -vvvv
sudo ansible-playbook playbooks/wazuh_configuration.yaml -i inventory -e @vars.yaml -vvvv 
sudo ansible-playbook playbooks/elk_provision.yaml -i inventory -e @vars.yaml -vvvv
sudo ansible-playbook playbooks/elk_configuration.yaml -i inventory -e @vars.yaml -vvvv 
```

## linux
- sets up linux machines (independent from AD)

```
sudo ansible-playbook playbooks/web-01_provision.yaml -i inventory -e @vars.yaml -vvvv
sudo ansible-playbook playbooks/web-01_configuration.yaml -i inventory -e @vars.yaml -vvvv 

sudo ansible-playbook playbooks/k8s-01_provision.yaml -i inventory -e @vars.yaml -vvvv
sudo ansible-playbook playbooks/k8s-01_configuration.yaml -i inventory -e @vars.yaml -vvvv 

sudo ansible-playbook playbooks/k8s-02_provision.yaml -i inventory -e @vars.yaml -vvvv
sudo ansible-playbook playbooks/k8s-02_configuration.yaml -i inventory -e @vars.yaml -vvvv d
```


## kali
- sets up kali machine for conducting attacks
- it's a downloaded KVM image, already installed

```
sudo ansible-playbook playbooks/kali_provision.yaml -i inventory -e @vars.yaml -vvvv
```


## windows / AD
- install Windows Server with Domain Controller
```
sudo ansible-playbook playbooks/dc-01_provision.yaml -i inventory -e @vars.yaml -vvvv
sudo ansible-playbook playbooks/dc-01_configuration.yaml -i inventory -e @vars.yaml -vvvv
```

- set up Active Directory
```
sudo ansible-playbook playbooks/active_directory.yaml -i inventory -e @vars.yaml -vvvv
```

- install Windows Server with IIS
```
sudo ansible-playbook playbooks/win-web-01_provision.yaml -i inventory -e @vars.yaml -vvvv
sudo ansible-playbook playbooks/win-web-01_configuration.yaml -i inventory -e @vars.yaml -vvvv
```

- optional - update machines
```
sudo ansible-playbook playbooks/update_machines.yaml -i inventory -e @vars.yaml -vvvv
```



## other

### install wazuh agent on pfsense


install wazuh-agent:
```
nano /usr/local/etc/pkg/repos/pfSense.conf
FreeBSD: { enabled: yes }
nano /usr/local/etc/pkg/repos/FreeBSD.conf
FreeBSD: { enabled: yes }

pkg update
pkg search wazuh-agent
pkg install wazuh-agent-x.xx.x

nano /usr/local/etc/pkg/repos/pfSense.conf
FreeBSD: { enabled: yes }
nano /usr/local/etc/pkg/repos/FreeBSD.conf
FreeBSD: { enabled: yes }

pkg clean
pkg update

cp /etc/localtime /var/ossec/etc/


vi /var/ossec/etc/ossec.conf

  <client>
    <server>
      <address>wazuh.nest.lan</address>
      <port>1514</port>
      <protocol>tcp</protocol>
    </server>
    <config-profile>freebsd, freebsd14</config-profile>
    <crypto_method>aes</crypto_method>
  </client>

<localfile>
    <log_format>json</log_format>
    <location>/var/log/suricata/*/eve.json</location>
</localfile>

<localfile>
        <log_format>syslog</log_format>
        <location>/var/log/filter.log</location>
</localfile>


sysrc wazuh_agent_enable="YES"
ln -s /usr/local/etc/rc.d/wazuh-agent /usr/local/etc/rc.d/wazuh-agent.sh
service wazuh-agent start

echo '0 16 * * * find /var/ossec/logs/ossec/ -d 1 -mtime +30 -type d -exec rm -rf {} \; > /dev/null' > mycron.txt
crontab mycron.txt
rm mycron.txt

```
