#!/bin/bash
domain=$1
rate_limit=${2:-50}
delay=${3:-0.2}
timeout_sec=${4:-1800}
wordlist=${5:-"/usr/share/seclists/Discovery/Web-Content/directory-list-2.3-medium.txt"}

if [ -z "$domain" ]; then
    echo "Usage: $0 domain.com [rate_limit] [delay] [timeout] [wordlist_path]"
    exit 1
fi

output_dir="${domain}_enum_$(date +%F_%H-%M)"
mkdir -p "$output_dir" && cd "$output_dir"

echo "[+] Starting PRO LEVEL Web Recon for: $domain"
echo "--------------------------------------------------------"
echo "Rate Limit: $rate_limit | Delay: $delay | Timeout: $timeout_sec s"
echo "Wordlist: $wordlist"
echo "--------------------------------------------------------"

################################
# 0. Subdomain Enum & Live Hosts
################################
echo "[+] [Subfinder] Enumerating Subdomains"
subfinder -d $domain -all -silent -o subdomains.txt 2>/dev/null

echo "[+] [Httpx] Probing Live Hosts"
cat subdomains.txt | httpx -silent -threads $rate_limit -o live_hosts.txt
# Ensure main domain is in live_hosts even if subfinder misses it
grep -q "$domain" live_hosts.txt || echo "https://$domain" >> live_hosts.txt

#############################
# 1. Directory Enumeration
#############################
echo "[+] [FFUF] Directory brute force"
timeout $timeout_sec ffuf -u https://$domain/FUZZ \
    -w "$wordlist" \
    -t $rate_limit -p $delay -mc 200,301,302 -o ffuf_dir.txt

echo "[+] [Dirsearch] Directory brute force"
timeout $timeout_sec dirsearch -u https://$domain \
    -e php,html,js,json,txt,conf,log \
    -w "$wordlist" \
    --rate-limit $(echo "1/$delay" | bc) \
    -t $rate_limit -o dirsearch_dir.txt

echo "[+] [Feroxbuster] Directory brute force"
timeout $timeout_sec feroxbuster -u https://$domain \
    -w "$wordlist" \
    -t $rate_limit -d 1 -x php,html,js,json,txt,conf,log \
    --silent -o feroxbuster_dir.txt

cat ffuf_dir.txt dirsearch_dir.txt feroxbuster_dir.txt 2>/dev/null | sort -u > all_directories.txt

################################
# 2. Endpoint Identification
################################
echo "[+] Collecting historical URLs (Wayback, GAU, Katana)"
gauplus $domain > gau_urls.txt 2>/dev/null
waybackurls $domain >> gau_urls.txt 2>/dev/null
katana -u https://$domain -jc -d 5 -silent >> gau_urls.txt
sort -u gau_urls.txt > all_urls.txt

echo "[+] Extracting JS files downlaod"
grep -E "\.js($|\?)" all_urls.txt | sort -u > js_files.txt
mkdir -p js && cd js
while read url; do wget --no-check-certificate -q "$url"; done < ../js_files.txt
cd ..

echo "[+] Extracting JS endpoints using LinkFinder"
python3 ~/tools/LinkFinder/linkfinder.py -i "js/*.js" -o cli > js_endpoints.txt 2>/dev/null

################################
# 3. Parameter Discovery
################################
echo "[+] Discovering parameters from multiple sources"
cat all_urls.txt | grep "=" | sort -u > params_raw.txt

# GF patterns for quick filtering
for pattern in xss ssrf sqli lfi redirect; do
    gf $pattern params_raw.txt > "params_${pattern}.txt" 2>/dev/null
done

echo "[+] [ParamSpider] Crawling for parameters"
paramspider -d $domain --exclude woff,css,js,png,svg,jpg --level high --output paramspider.txt 2>/dev/null

echo "[+] [Arjun] Parameter fuzzing"
arjun -i all_urls.txt -oT arjun_params.txt 2>/dev/null

cat params_raw.txt paramspider.txt arjun_params.txt 2>/dev/null | sort -u > all_params.txt

################################
# 4. Vulnerability Scanning (NEW)
################################
echo "[+] [Nuclei] Scanning for vulnerabilities on Live Hosts"
nuclei -l live_hosts.txt -t cves,exposures,vulnerabilities -c $rate_limit -silent -o nuclei_results.txt

################################
# 5. Output Summary
################################
echo "--------------------------------------------------------"
echo "[+] PRO LEVEL Enumeration complete!"
echo "Results saved in $(pwd):"
echo " - subdomains.txt (Discovered Subdomains)"
echo " - live_hosts.txt (Alive Web Servers)"
echo " - all_directories.txt (Directory Brute Force paths)"
echo " - js_endpoints.txt (JS Endpoints)"
echo " - all_params.txt (Discovered Parameters)"
echo " - nuclei_results.txt (Nuclei Vulnerability Findings)"
echo "--------------------------------------------------------"
