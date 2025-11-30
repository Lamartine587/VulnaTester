import tkinter as tk
from tkinter import scrolledtext, messagebox
import threading
from scanner import VulnerabilityScanner


class ScannerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("EduSec Vulnerability Scanner")
        self.root.geometry("700x500")
        self.root.configure(bg="#f0f0f0")

        # Title Label
        self.label_title = tk.Label(root, text="Web Vulnerability Scanner", font=("Arial", 16, "bold"), bg="#f0f0f0")
        self.label_title.pack(pady=10)

        # URL Input Frame
        self.frame_input = tk.Frame(root, bg="#f0f0f0")
        self.frame_input.pack(pady=5)

        self.label_url = tk.Label(self.frame_input, text="Target URL:", bg="#f0f0f0")
        self.label_url.pack(side=tk.LEFT, padx=5)

        self.entry_url = tk.Entry(self.frame_input, width=50)
        self.entry_url.pack(side=tk.LEFT, padx=5)
        self.entry_url.insert(0, "http://")

        # Scan Button
        self.btn_scan = tk.Button(root, text="Start Security Scan", command=self.start_scan_thread, bg="#d9534f",
                                  fg="white", font=("Arial", 10, "bold"))
        self.btn_scan.pack(pady=10)

        # Log Window
        self.text_log = scrolledtext.ScrolledText(root, width=80, height=20, font=("Consolas", 9))
        self.text_log.pack(padx=10, pady=10)

        # Add tags for coloring text
        self.text_log.tag_config('RED', foreground='red')
        self.text_log.tag_config('GREEN', foreground='green')
        self.text_log.tag_config('YELLOW', foreground='#cc9900')  # Darker yellow for visibility on white
        self.text_log.tag_config('BLUE', foreground='blue')
        self.text_log.tag_config('CYAN', foreground='#008b8b')
        self.text_log.tag_config('NORMAL', foreground='black')

    def log_message(self, message, color=None):
        """
        Callback function used by the scanner to print to the GUI.
        Translates Colorama colors to Tkinter tags.
        """
        tag = "NORMAL"
        from colorama import Fore

        if color == Fore.RED:
            tag = "RED"
        elif color == Fore.GREEN:
            tag = "GREEN"
        elif color == Fore.YELLOW:
            tag = "YELLOW"
        elif color == Fore.BLUE:
            tag = "BLUE"
        elif color == Fore.CYAN:
            tag = "CYAN"

        self.text_log.insert(tk.END, message + "\n", tag)
        self.text_log.see(tk.END)

    def prompt_user(self, message):
        """
        Callback function for the verification step.
        Uses askokcancel so the user can break the verification loop.
        """
        # If the user clicks OK, we return "" (continue).
        # If the user clicks Cancel, we return "exit" (stop loop).
        proceed = messagebox.askokcancel("Verification Required", message)
        if proceed:
            return ""
        else:
            return "exit"

    def start_scan_thread(self):
        """Runs the scan in a separate thread to prevent freezing."""
        url = self.entry_url.get()
        if not url.startswith("http"):
            messagebox.showerror("Error", "URL must start with http:// or https://")
            return

        self.btn_scan.config(state=tk.DISABLED, text="Scanning...")
        self.text_log.delete(1.0, tk.END)  # Clear logs

        # Create a thread to run the scan
        scan_thread = threading.Thread(target=self.run_scan, args=(url,))
        scan_thread.daemon = True
        scan_thread.start()

    def run_scan(self, url):
        # Initialize scanner with GUI callbacks
        scanner = VulnerabilityScanner(
            target_url=url,
            output_callback=self.log_message,
            input_callback=self.prompt_user
        )
        scanner.start()

        # Reset button when done (using root.after to be thread-safe)
        self.root.after(0, lambda: self.btn_scan.config(state=tk.NORMAL, text="Start Security Scan"))


if __name__ == "__main__":
    root = tk.Tk()
    app = ScannerGUI(root)
    root.mainloop()