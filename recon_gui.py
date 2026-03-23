import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import subprocess
import threading
import os
import sys
import signal

class ReconGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Web Recon Tool (PRO LEVEL)")
        self.root.geometry("900x700")
        
        # Configure overall style
        style = ttk.Style()
        if "clam" in style.theme_names():
            style.theme_use('clam')
            
        style.configure('TFrame', background='#1e1e1e')
        style.configure('TLabel', background='#1e1e1e', foreground='#ffffff', font=('Arial', 10))
        style.configure('TButton', font=('Arial', 10, 'bold'), padding=5)
        self.root.configure(bg='#1e1e1e')

        # Header Title
        tk.Label(
            self.root, 
            text="Bug Bounty / Web Reconnaissance Automation", 
            bg='#1e1e1e', fg='#00ff00', font=("Arial", 16, "bold")
        ).pack(pady=10)

        # Input Frame Setup
        input_frame = ttk.Frame(root, padding="15")
        input_frame.pack(fill=tk.X, padx=10, pady=5)

        # Row 0: Target Domain
        ttk.Label(input_frame, text="Target Domain:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.domain_var = tk.StringVar()
        self.domain_entry = ttk.Entry(input_frame, textvariable=self.domain_var, width=30, font=('Arial', 10))
        self.domain_entry.grid(row=0, column=1, sticky=tk.W, padx=10)

        # Row 0: Performance
        ttk.Label(input_frame, text="Delay (sec):").grid(row=0, column=2, sticky=tk.W, pady=5, padx=10)
        self.delay_var = tk.StringVar(value="0.2")
        ttk.Entry(input_frame, textvariable=self.delay_var, width=8, font=('Arial', 10)).grid(row=0, column=3, sticky=tk.W)

        # Row 1: Wordlist
        ttk.Label(input_frame, text="Wordlist:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.wordlist_var = tk.StringVar(value="/usr/share/seclists/Discovery/Web-Content/directory-list-2.3-medium.txt")
        self.wordlist_entry = ttk.Entry(input_frame, textvariable=self.wordlist_var, width=30, font=('Arial', 10))
        self.wordlist_entry.grid(row=1, column=1, sticky=tk.W, padx=10)
        
        # Wordlist actions frame 
        wl_btn_frame = ttk.Frame(input_frame)
        wl_btn_frame.grid(row=1, column=2, columnspan=2, sticky=tk.W, padx=5)
        
        tk.Button(wl_btn_frame, text="Browse", command=self.browse_wordlist, bg='#333333', fg='white', relief=tk.FLAT).pack(side=tk.LEFT, padx=2)
        tk.Button(wl_btn_frame, text="Create/Edit", command=self.open_wordlist_editor, bg='#333333', fg='white', relief=tk.FLAT).pack(side=tk.LEFT, padx=2)

        # Row 2 Inputs
        ttk.Label(input_frame, text="Rate Limit (Threads):").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.rate_var = tk.StringVar(value="50")
        ttk.Entry(input_frame, textvariable=self.rate_var, width=15, font=('Arial', 10)).grid(row=2, column=1, sticky=tk.W, padx=10)

        ttk.Label(input_frame, text="Timeout (sec):").grid(row=2, column=2, sticky=tk.W, pady=5, padx=10)
        self.timeout_var = tk.StringVar(value="1800")
        ttk.Entry(input_frame, textvariable=self.timeout_var, width=8, font=('Arial', 10)).grid(row=2, column=3, sticky=tk.W)

        # Right-side Buttons Container
        ctrl_frame = ttk.Frame(input_frame)
        ctrl_frame.grid(row=0, column=4, rowspan=3, padx=15, sticky=tk.E)

        # Run Button
        self.run_btn = tk.Button(
            ctrl_frame, text="🚀 START RECON", command=self.start_recon,
            bg='#006400', fg='white', font=('Arial', 10, 'bold'),
            activebackground='#00aa00', activeforeground='white',
            relief=tk.FLAT, padx=15, pady=5, width=15
        )
        self.run_btn.pack(pady=2)

        # Container for Skip and Stop side-by-side
        action_frame = ttk.Frame(ctrl_frame)
        action_frame.pack(pady=2)
        
        # Skip Tool Button
        self.skip_btn = tk.Button(
            action_frame, text="⏭ SKIP TOOL", command=self.skip_step,
            bg='#b8860b', fg='white', font=('Arial', 9, 'bold'),
            activebackground='#daa520', activeforeground='white',
            relief=tk.FLAT, padx=5, pady=5, state=tk.DISABLED
        )
        self.skip_btn.pack(side=tk.LEFT, padx=(0,2))

        # Stop Scan Button
        self.stop_btn = tk.Button(
            action_frame, text="🛑 STOP SCAN", command=self.stop_scan,
            bg='#8b0000', fg='white', font=('Arial', 9, 'bold'),
            activebackground='#ff0000', activeforeground='white',
            relief=tk.FLAT, padx=5, pady=5, state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.LEFT, padx=(2,2))

        # Update Tools Button
        self.update_btn = tk.Button(
            action_frame, text="🔄 UPDATE TOOLS", command=self.update_tools,
            bg='#4682b4', fg='white', font=('Arial', 9, 'bold'),
            activebackground='#5f9ea0', activeforeground='white',
            relief=tk.FLAT, padx=5, pady=5
        )
        self.update_btn.pack(side=tk.LEFT, padx=(2,0))

        # Output Terminal Setup
        output_frame = ttk.Frame(root, padding="10")
        output_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        ttk.Label(output_frame, text="Terminal Output:").pack(anchor=tk.W, pady=(0,5))
        
        self.output_text = scrolledtext.ScrolledText(
            output_frame, 
            bg="#0c0c0c", fg="#00ff00", 
            font=("Consolas", 10), insertbackground='white'
        )
        self.output_text.pack(fill=tk.BOTH, expand=True)

        self.process = None
        self.bash_process_pid = None
        self.is_stopping = False

    def browse_wordlist(self):
        filename = filedialog.askopenfilename(title="Select Wordlist", filetypes=(("Text Files", "*.txt"), ("All Files", "*.*")))
        if filename:
            self.wordlist_var.set(filename)

    def open_wordlist_editor(self):
        editor = tk.Toplevel(self.root)
        editor.title("Create / Edit Wordlist")
        editor.geometry("400x500")
        editor.configure(bg="#1e1e1e")
        
        tk.Label(editor, text="Enter words (one per line):", bg='#1e1e1e', fg='white').pack(pady=5)
        
        text_area = scrolledtext.ScrolledText(editor, bg="#2d2d2d", fg="white", font=("Courier", 10))
        text_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        current_path = self.wordlist_var.get()
        if os.path.isfile(current_path) and os.path.getsize(current_path) < 1024 * 1024 * 5:
            try:
                with open(current_path, 'r', encoding='utf-8') as f:
                    text_area.insert(1.0, f.read())
            except Exception:
                pass
                
        def save_wordlist():
            save_path = filedialog.asksaveasfilename(defaultextension=".txt", title="Save Wordlist As", filetypes=(("Text Files", "*.txt"),))
            if save_path:
                try:
                    with open(save_path, 'w', encoding='utf-8') as f:
                        f.write(text_area.get(1.0, tk.END))
                    self.wordlist_var.set(save_path)
                    editor.destroy()
                    messagebox.showinfo("Success", f"Wordlist saved to {save_path}")
                except Exception as e:
                    messagebox.showerror("Error", f"Could not save file:\n{e}")

        tk.Button(editor, text="Save & Use as Wordlist", command=save_wordlist, bg='#006400', fg='white', font=('Arial', 10, 'bold')).pack(pady=10)

    def start_recon(self):
        domain = self.domain_var.get().strip()
        if not domain:
            messagebox.showerror("Error", "Please enter a target domain.")
            return

        delay = self.delay_var.get()
        rate = self.rate_var.get()
        timeout_val = self.timeout_var.get()
        wordlist = self.wordlist_var.get()

        self.run_btn.config(state=tk.DISABLED, bg='#444444', text="⏳ RUNNING...")
        self.skip_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.NORMAL)
        self.update_btn.config(state=tk.DISABLED)
        
        self.output_text.delete(1.0, tk.END)
        self.output_text.insert(tk.END, f"[*] Initializing PRO LEVEL recon for {domain}...\n")
        self.output_text.insert(tk.END, f"[*] Configure: Threads: {rate} | Delay: {delay}s | Timeout: {timeout_val}s \n")
        self.output_text.insert(tk.END, f"[*] Subdomain Enum -> Host Discovery -> Fuzzing -> Vuln Scanning\n")
        self.output_text.insert(tk.END, "-"*60 + "\n")

        self.is_stopping = False
        threading.Thread(target=self.run_script, args=(domain, rate, delay, timeout_val, wordlist), daemon=True).start()

    def run_script(self, domain, rate, delay, timeout_val, wordlist):
        script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "recon_backend.sh")
        
        if not os.path.exists(script_path):
            self.root.after(0, self.append_output, f"[!] FATAL: Backend script not found at {script_path}\n")
            self.root.after(0, self.reset_buttons)
            return

        if sys.platform != "win32":
            os.system(f"chmod +x {script_path}")

        try:
            executable = "bash" if sys.platform != "win32" else "wsl"
            cmd = [executable, script_path, domain, rate, delay, timeout_val, wordlist]
            
            # Use process groups on non-Windows to allow killing the entire tree easily
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                preexec_fn=os.setsid if sys.platform != "win32" else None
            )
            self.bash_process_pid = self.process.pid

            for line in iter(self.process.stdout.readline, ''):
                self.root.after(0, self.append_output, line)

            self.process.stdout.close()
            self.process.wait()

            if self.is_stopping:
                msg = f"\n[!] SCAN ABORTED BY USER.\n"
            else:
                msg = f"\n[*] Process finished with exit code {self.process.returncode}\n"
            self.root.after(0, self.append_output, msg)

        except Exception as e:
            self.root.after(0, self.append_output, f"\n[!] Error executing script: {str(e)}\n")

        finally:
            self.root.after(0, self.reset_buttons)

    def skip_step(self):
        if self.bash_process_pid:
            self.append_output("\n[!] Attempting to skip current step...\n")
            try:
                if sys.platform != "win32":
                    os.system(f"pkill -P {self.bash_process_pid}")
                else:
                    os.system("wsl pkill -f 'ffuf|dirsearch|feroxbuster|gauplus|katana|waybackurls|paramspider|arjun|subfinder|httpx|nuclei'")
            except Exception as e:
                self.append_output(f"\n[!] Error skipping step: {str(e)}\n")

    def stop_scan(self):
        if self.bash_process_pid:
            self.is_stopping = True
            self.append_output("\n[!] 🛑 INITIATING SCAN STOP. Terminating all tasks...\n")
            self.stop_btn.config(state=tk.DISABLED)
            self.skip_btn.config(state=tk.DISABLED)
            
            try:
                if sys.platform != "win32":
                    os.killpg(os.getpgid(self.process.pid), signal.SIGTERM)
                else:
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(self.process.pid)], capture_output=True)
                    os.system("wsl pkill -f 'ffuf|dirsearch|feroxbuster|gauplus|katana|waybackurls|paramspider|arjun|subfinder|httpx|nuclei|bash'")
            except Exception as e:
                self.append_output(f"\n[!] Error stopping scan: {str(e)}\n")

    def update_tools(self):
        self.output_text.delete(1.0, tk.END)
        self.output_text.insert(tk.END, "[*] Initiating Weekly Tool Update sequence...\n")
        self.output_text.insert(tk.END, "[*] Note: Linux APT updates may require sudo password in the parent terminal.\n")
        self.output_text.insert(tk.END, "-"*60 + "\n")
        
        self.run_btn.config(state=tk.DISABLED)
        self.update_btn.config(state=tk.DISABLED)
        
        def run_update():
            script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "updater.sh")
            
            if not os.path.exists(script_path):
                self.root.after(0, self.append_output, f"[!] Updater script not found at {script_path}\n")
                self.root.after(0, self.reset_buttons)
                return

            if sys.platform != "win32":
                os.system(f"chmod +x {script_path}")

            try:
                executable = "bash" if sys.platform != "win32" else "wsl"
                self.process = subprocess.Popen(
                    [executable, script_path],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1
                )
                
                for line in iter(self.process.stdout.readline, ''):
                    self.root.after(0, self.append_output, line)

                self.process.stdout.close()
                self.process.wait()
                
                self.root.after(0, self.append_output, f"\n[*] Updates finished with exit code {self.process.returncode}\n")

            except Exception as e:
                self.root.after(0, self.append_output, f"\n[!] Error running update: {str(e)}\n")
            finally:
                self.root.after(0, self.reset_buttons)
                
        threading.Thread(target=run_update, daemon=True).start()

    def append_output(self, text):
        self.output_text.insert(tk.END, text)
        self.output_text.see(tk.END)

    def reset_buttons(self):
        self.run_btn.config(state=tk.NORMAL, bg='#006400', text="🚀 START RECON")
        self.skip_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.DISABLED)
        self.update_btn.config(state=tk.NORMAL)
        self.process = None
        self.bash_process_pid = None
        self.is_stopping = False

if __name__ == "__main__":
    root = tk.Tk()
    app = ReconGUI(root)
    root.mainloop()
