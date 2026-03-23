#!/bin/bash
# Advanced Web Recon Tool - Weekly Updater
echo "========================================================"
echo "[*] Starting Tool Update Sequence"
echo "========================================================"

echo "[+] 1. Updating APT packages"
echo "[!] (This might require sudo password if executed in terminal)"
sudo apt update
sudo apt install --only-upgrade -y ffuf dirsearch feroxbuster seclists python3-pip golang-go bc git wget 2>/dev/null

echo -e "\n[+] 2. Updating core Go-based recon tools"
export PATH=$PATH:~/go/bin
go install github.com/tomnomnom/waybackurls@latest
go install github.com/projectdiscovery/katana/cmd/katana@latest
go install github.com/corneacristian/gauplus/cmd/gauplus@latest
go install github.com/tomnomnom/gf@latest

echo -e "\n[+] 3. Updating Pro-Level Go tools"
go install github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest
go install github.com/projectdiscovery/httpx/cmd/httpx@latest
go install github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest

echo -e "\n[+] 4. Updating Nuclei Vulnerability Templates"
nuclei -update-templates

echo -e "\n[+] 5. Updating Python-based tools"
pip3 install --upgrade arjun --break-system-packages 2>/dev/null || pip3 install --upgrade arjun

echo "========================================================"
echo "[*] All tool updates completed successfully!"
echo "========================================================"
