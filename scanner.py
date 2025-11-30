import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import sys
import os
import random
import string
import time
from colorama import init, Fore, Style

# Initialize colorama
init(autoreset=True)


class VulnerabilityScanner:
    def __init__(self, target_url, output_callback=None, input_callback=None):
        self.target_url = target_url
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': 'EduSecScanner/1.0'})
        self.vulnerabilities = []

        # If no callback provided, default to standard print/input
        self.output_callback = output_callback if output_callback else self._default_print
        self.input_callback = input_callback if input_callback else self._default_input

    def _default_print(self, text, color=None):
        """Default CLI printer with colors"""
        if color:
            print(f"{color}{text}{Style.RESET_ALL}")
        else:
            print(text)

    def _default_input(self, prompt_text):
        """Default CLI input prompt"""
        return input(f"{Fore.WHITE}{prompt_text}{Style.RESET_ALL}")

    def log(self, text, color=None):
        """Sends log to the assigned output (CLI or GUI)"""
        self.output_callback(text, color)

    def generate_verification_token(self):
        return ''.join(random.choices(string.ascii_letters + string.digits, k=16))

    def verify_ownership(self):
        token = self.generate_verification_token()

        self.log("\n[!] SECURITY CHECK: OWNERSHIP VERIFICATION REQUIRED", Fore.YELLOW)
        self.log(f"To prevent unauthorized scanning, you must prove you own {self.target_url}.")
        self.log(f"Please create a file named 'verify.html' at your website root.")
        self.log(f"The file content must be exactly: {token}", Fore.GREEN)
        self.log(f"Expected URL: {self.target_url.rstrip('/')}/verify.html")

        # --- LOOP STARTS HERE ---
        while True:
            # Ask user to proceed or exit
            user_response = self.input_callback(
                "\nUpload the file, then press Enter to verify (or type 'exit' to cancel)...")

            # Check if user wants to quit
            if user_response and 'exit' in user_response.lower():
                self.log("[-] Verification cancelled by user.", Fore.RED)
                return False

            self.log("[*] Checking for verification file...", Fore.CYAN)

            try:
                verify_url = urljoin(self.target_url, "verify.html")
                # Add a timestamp to prevent caching
                response = self.session.get(f"{verify_url}?t={int(time.time())}")

                if token in response.text:
                    self.log("[+] Ownership verified! Starting scan...", Fore.GREEN)
                    return True
                else:
                    self.log("[-] Verification failed. Token not found.", Fore.RED)
                    self.log(f"    Expected: {token}")
                    self.log(f"    Found (first 50 chars): {response.text[:50].strip()}...")
                    self.log("[!] Please fix the file and try again.", Fore.YELLOW)
                    # Loop continues...
            except Exception as e:
                self.log(f"[-] Error connecting to verification URL: {e}", Fore.RED)
                self.log("[!] Ensure the server is reachable and try again.", Fore.YELLOW)
                # Loop continues...

    def get_forms(self, url):
        try:
            content = self.session.get(url).content
            soup = BeautifulSoup(content, "html.parser")
            return soup.find_all("form")
        except:
            return []

    def submit_form(self, form, value, url):
        action = form.get("action")
        post_url = urljoin(url, action)
        method = form.get("method")

        inputs_list = form.find_all("input")
        post_data = {}

        for input_tag in inputs_list:
            input_name = input_tag.get("name")
            input_type = input_tag.get("type")
            input_value = input_tag.get("value")

            if input_type == "text":
                input_value = value

            post_data[input_name] = input_value

        if method == "post":
            return self.session.post(post_url, data=post_data)
        return self.session.get(post_url, params=post_data)

    def scan_xss(self, url):
        forms = self.get_forms(url)
        self.log(f"[*] Detected {len(forms)} forms on {url}", Fore.CYAN)

        js_payload = "<script>console.log('VULN')</script>"

        for form in forms:
            self.log("[*] Testing form for XSS...", Fore.YELLOW)
            try:
                response = self.submit_form(form, js_payload, url)
                if js_payload in response.text:
                    self.log(f"[!] XSS Vulnerability Detected on {url}", Fore.RED)
                    self.vulnerabilities.append(f"XSS in form on {url}")
                else:
                    self.log("[+] Form seems safe from simple XSS.", Fore.GREEN)
            except Exception as e:
                self.log(f"[!] Error submitting form: {e}", Fore.RED)

    def scan_sqli(self, url):
        forms = self.get_forms(url)
        sqli_payload = "' OR '1'='1"

        for form in forms:
            self.log("[*] Testing form for SQL Injection...", Fore.YELLOW)
            try:
                response = self.submit_form(form, sqli_payload, url)
                errors = ["mysql", "syntax error", "sql", "warning: mysql"]
                if any(error in response.text.lower() for error in errors):
                    self.log(f"[!] Possible SQL Injection Detected on {url}", Fore.RED)
                    self.vulnerabilities.append(f"SQLi in form on {url}")
                else:
                    self.log("[+] No obvious SQL errors triggered.", Fore.GREEN)
            except:
                pass

    def start(self):
        if not self.output_callback == self._default_print:
            # If running in GUI, don't clear screen
            pass
        else:
            os.system('cls' if os.name == 'nt' else 'clear')

        self.log("=== Python Web Vulnerability Scanner ===", Fore.BLUE)

        if not self.verify_ownership():
            self.log("Exiting due to verification failure or cancellation.", Fore.RED)
            return

        self.log(f"\n[*] Starting Crawl & Scan for: {self.target_url}", Fore.BLUE)
        self.scan_xss(self.target_url)
        self.scan_sqli(self.target_url)

        self.log("\n=== Scan Complete ===", Fore.BLUE)
        if self.vulnerabilities:
            self.log(f"Found {len(self.vulnerabilities)} issues:", Fore.RED)
            for v in self.vulnerabilities:
                self.log(f"- {v}")
        else:
            self.log("No vulnerabilities found with current payloads.", Fore.GREEN)


if __name__ == "__main__":
    try:
        url_input = input("Enter target URL (e.g., http://example.com): ")
        scanner = VulnerabilityScanner(url_input)
        scanner.start()
    except KeyboardInterrupt:
        print("\n[!] Scan interrupted by user.")