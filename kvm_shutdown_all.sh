for i in commander k8s-01 k8s-02 pfsense wazuh web-01 kali dc-01 win-web-01 elk; do virsh shutdown $i; done
