#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import dns.resolver
import whois
import re
import socket
import datetime
from colorama import init, Fore
import os
import tkinter as tk
from tkinter import messagebox

init(autoreset=True)

# Get desktop path for saving files
if os.name == 'nt':  # Windows
    DESKTOP_PATH = os.path.join(os.path.join(os.environ['USERPROFILE']), 'Desktop')
else:  # macOS and Linux
    DESKTOP_PATH = os.path.join(os.path.join(os.path.expanduser('~')), 'Desktop')

# Create desktop directory if it doesn't exist
if not os.path.exists(DESKTOP_PATH):
    DESKTOP_PATH = os.path.expanduser("~")  # Fallback to home directory

# ---------- توابع اصلی -----------
def get_ip_addresses(domain):
    try:
        return list({socket.gethostbyname(domain)})
    except Exception:
        return []

def get_subdomains(domain, wordlist=None):
    subdomains = []
    if wordlist is None:
        wordlist = ["www", "mail", "ftp", "admin", "portal", "dev", "test", "api"]
    for sub in wordlist:
        full_domain = f"{sub}.{domain}"
        try:
            socket.gethostbyname(full_domain)
            subdomains.append(full_domain)
        except Exception:
            continue
    return subdomains

def get_dns_servers(domain):
    try:
        answers = dns.resolver.resolve(domain, 'NS')
        return [rdata.to_text() for rdata in answers]
    except Exception:
        return []

def get_emails_and_urls(domain):
    emails = set()
    urls = set()
    try:
        r = requests.get(f"http://{domain}", timeout=5)
        html = r.text
        emails.update(re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", html))
        urls.update(re.findall(r"https?://[^\s\"'>]+", html))
    except Exception:
        pass
    return list(emails), list(urls)

def get_whois_info(domain):
    try:
        return whois.whois(domain)
    except Exception:
        return None

def spiderfoot_like_scan(domain, output_file=None):
    # If output file is provided but no path, save to desktop
    if output_file and not os.path.isabs(output_file):
        output_file = os.path.join(DESKTOP_PATH, output_file)

    final_path = None
    file_handle = None
    if output_file:
        final_path = os.path.expanduser(output_file)
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(final_path), exist_ok=True)
            file_handle = open(final_path, "w", encoding="utf-8")
        except Exception as e:
            print(Fore.RED + f"[!] Error opening file: {e}")
            file_handle = None

    header = "="*50 + f"\nOSINT Report for {domain} - {datetime.datetime.now()}\n" + "="*50
    print(Fore.CYAN + header)
    if file_handle: file_handle.write(header + "\n")

    # Subdomains
    subs = get_subdomains(domain)
    print(Fore.YELLOW + "\nSubdomains:")
    for s in subs or ["No subdomains found"]:
        print(Fore.GREEN + " - " + s)
        if file_handle: file_handle.write(" - " + s + "\n")

    # IPs
    ips = get_ip_addresses(domain)
    print(Fore.YELLOW + "\nIP addresses:")
    for ip in ips or ["No IP addresses found"]:
        print(Fore.GREEN + " - " + ip)
        if file_handle: file_handle.write(" - " + ip + "\n")

    # DNS
    dns_servers = get_dns_servers(domain)
    print(Fore.YELLOW + "\nDNS servers:")
    for ns in dns_servers or ["No DNS servers found"]:
        print(Fore.GREEN + " - " + ns)
        if file_handle: file_handle.write(" - " + ns + "\n")

    # WHOIS
    whois_info = get_whois_info(domain)
    print(Fore.YELLOW + "\nWHOIS info:")
    if whois_info:
        try:
            for key in ["registrar", "creation_date", "expiration_date", "name_servers"]:
                val = whois_info.get(key, "N/A") if hasattr(whois_info, "get") else getattr(whois_info, key, "N/A")
                print(Fore.GREEN + f"{key}: {val}")
                if file_handle: file_handle.write(f"{key}: {val}\n")
        except Exception:
            print(Fore.GREEN + str(whois_info))
            if file_handle: file_handle.write(str(whois_info) + "\n")
    else:
        print(Fore.RED + " WHOIS not found")

    # Emails & URLs
    emails, urls = get_emails_and_urls(domain)
    print(Fore.YELLOW + "\nEmails:")
    for e in emails or ["No emails found"]:
        print(Fore.GREEN + " - " + e)
        if file_handle: file_handle.write(" - " + e + "\n")
    print(Fore.YELLOW + "\nURLs:")
    for u in urls or ["No URLs found"]:
        print(Fore.GREEN + " - " + u)
        if file_handle: file_handle.write(" - " + u + "\n")

    if file_handle:
        file_handle.close()
        print(Fore.CYAN + f"\n✅ Report saved to {final_path}")
        try:
            root = tk.Tk(); root.withdraw()
            messagebox.showinfo("Report Saved", f"Saved to:\n{final_path}")
            root.destroy()
        except:
            pass

# ---------- حلقه تعاملی -----------
def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

if __name__ == "__main__":
    while True:
        try:
            target = input(Fore.CYAN + "\nEnter target domain (or 'exit' to quit): " + Fore.RESET).strip()
            if target.lower() in ("exit", "quit"):
                print(Fore.YELLOW + "Bye 👋")
                break

            outfile = input(Fore.CYAN + f"Enter output file (will be saved to Desktop, or leave blank): " + Fore.RESET).strip()
            if outfile == "":
                outfile = None
            elif not outfile.endswith('.txt'):
                outfile += '.txt'  # Add .txt extension if not provided

            spiderfoot_like_scan(target, outfile)

        except Exception as e:
            print(Fore.RED + f"[!] Error: {e}")
            print(Fore.YELLOW + "Please try again...")
            continue  # Skip the "Press Enter" prompt and restart the loop

        input(Fore.YELLOW + "\nPress Enter to continue...")
        clear_screen()
