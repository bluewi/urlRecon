# Kali Linux Installation & Setup Guide

This guide covers how to set up the dependencies required by your Advanced Web Recon tool in a fresh Kali Linux environment.

## 1. System Packages (APT)

First, install the core tools that are readily available in the Kali Linux package repositories:

```bash
sudo apt update
sudo apt install -y ffuf dirsearch feroxbuster seclists python3-pip golang-go bc git wget
```

*Note: The `bc` package is needed for the math calculation in your `dirsearch` rate-limit logic.*

## 2. Go-Based Tools (PRO Features)

The following tools need to be installed via Go. Ensure your `GOPATH` and `GOBIN` are configured in your `.bashrc` or `.zshrc` (by default, `~/go/bin` should be in your path).

```bash
# Add to your ~/.zshrc or ~/.bashrc if not already there:
# export PATH=$PATH:~/go/bin

# Core Recon tools
go install github.com/tomnomnom/waybackurls@latest
go install github.com/projectdiscovery/katana/cmd/katana@latest
go install github.com/corneacristian/gauplus/cmd/gauplus@latest
go install github.com/tomnomnom/gf@latest

# Pro-Level Tools (Subdomains, Live Hosts, Vulnerability Scanning)
go install github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest
go install github.com/projectdiscovery/httpx/cmd/httpx@latest
go install github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest

# Important: Update nuclei templates before first run!
nuclei -update-templates
```

### 2.1 Setting up `gf` patterns
`gf` requires pattern files to know what it is looking for.
```bash
mkdir -p ~/.gf
cp ~/go/pkg/mod/github.com/tomnomnom/gf@*/examples/*.json ~/.gf
```

*For more advanced patterns (like `xss`, `sqli`), clone a community pattern collection:*
```bash
git clone https://github.com/1ndianl33t/Gf-Patterns
cp Gf-Patterns/*.json ~/.gf/
```

## 3. Python-Based Tools

### Arjun
Arjun can be installed directly using pip:
```bash
pip3 install arjun --break-system-packages
```
*(Note: On newer Kali versions, Debian limits global pip installs. Use `--break-system-packages` or set up pipx/virtualenv.)*

### ParamSpider
Clone from the source and install:
```bash
cd ~/Tools  # Or wherever you store your tools
git clone https://github.com/devanshbatham/ParamSpider
cd ParamSpider
pip3 install . --break-system-packages
```

### LinkFinder
Your script specifically expects LinkFinder to be in `~/tools/LinkFinder/linkfinder.py`. 

```bash
mkdir -p ~/tools
cd ~/tools
git clone https://github.com/GerbenJavado/LinkFinder.git
cd LinkFinder
pip3 install -r requirements.txt --break-system-packages
```

## 4. Running the Tool

1. Transfer `recon_backend.sh` and `recon_gui.py` to your Kali machine.
2. Provide execute permissions to the bash script:
   ```bash
   chmod +x recon_backend.sh
   ```
3. Run the GUI wrapper:
   ```bash
   python3 recon_gui.py
   ```

*The GUI will automatically capture and display the output of your tools executing in the background!*
