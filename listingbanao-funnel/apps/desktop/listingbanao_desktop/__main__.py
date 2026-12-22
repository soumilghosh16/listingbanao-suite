import os
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import ttk

import httpx
from dotenv import load_dotenv

from listingbanao_license.client import activate, load_cached_license

load_dotenv()


def activation_error_message(exc: Exception) -> str:
    if isinstance(exc, httpx.HTTPStatusError):
        detail = ""
        try:
            body = exc.response.json()
            detail = body.get("detail", "")
        except Exception:
            detail = exc.response.text
        if isinstance(detail, list):
            detail = "; ".join(str(item) for item in detail)
        detail = str(detail).strip()
        if detail:
            return detail
        return f"License check failed ({exc.response.status_code})."
    if isinstance(exc, httpx.RequestError):
        return "Could not reach the license server. Check your connection and try again."
    return "Activation failed. Check the email and license key."


def prompt_activation() -> bool:
    """Show the license window. Return True only after a successful activation."""
    root = tk.Tk()
    root.title("ListingBanao")
    root.resizable(False, False)
    activated = {"ok": False}

    frame = ttk.Frame(root, padding=20)
    frame.grid(row=0, column=0, sticky="nsew")

    ttk.Label(frame, text="Activate ListingBanao", font=("Segoe UI", 14, "bold")).grid(
        row=0, column=0, columnspan=2, sticky="w"
    )
    ttk.Label(
        frame,
        text="Enter the email and license key from your purchase email.",
        wraplength=380,
    ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(6, 14))

    ttk.Label(frame, text="Email").grid(row=2, column=0, sticky="w")
    email_var = tk.StringVar()
    email_entry = ttk.Entry(frame, textvariable=email_var, width=42)
    email_entry.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(2, 10))

    ttk.Label(frame, text="License key").grid(row=4, column=0, sticky="w")
    key_var = tk.StringVar()
    key_entry = ttk.Entry(frame, textvariable=key_var, width=42)
    key_entry.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(2, 12))

    status = tk.StringVar(value="")
    ttk.Label(frame, textvariable=status, wraplength=380, foreground="#9a3412").grid(
        row=6, column=0, columnspan=2, sticky="w", pady=(0, 12)
    )

    button = ttk.Button(frame, text="Activate")
    button.grid(row=7, column=0, sticky="w")

    def finish_success() -> None:
        activated["ok"] = True
        root.destroy()

    def finish_failure(exc: Exception) -> None:
        button.config(state="normal")
        email_entry.config(state="normal")
        key_entry.config(state="normal")
        status.set(activation_error_message(exc))

    def on_activate() -> None:
        email = email_var.get().strip()
        key = key_var.get().strip()
        if "@" not in email:
            status.set("Enter the email address from your order.")
            return
        if not key:
            status.set("Enter the license key.")
            return
        button.config(state="disabled")
        email_entry.config(state="disabled")
        key_entry.config(state="disabled")
        status.set("Checking license...")

        def work() -> None:
            try:
                activate(email, key)
            except Exception as exc:
                root.after(0, lambda caught=exc: finish_failure(caught))
                return
            root.after(0, finish_success)

        threading.Thread(target=work, daemon=True).start()

    button.config(command=on_activate)
    root.bind("<Return>", lambda _event: on_activate())
    email_entry.focus_set()

    root.update_idletasks()
    width, height = 440, root.winfo_reqheight()
    x = max(0, (root.winfo_screenwidth() - width) // 2)
    y = max(0, (root.winfo_screenheight() - height) // 2)
    root.geometry(f"{width}x{height}+{x}+{y}")
    root.mainloop()
    return activated["ok"]


def launch_listingbanao() -> None:
    app_dir = Path(os.environ.get("LISTINGBANAO_APP_DIR", "")).expanduser()
    if not app_dir.is_dir():
        print(f"Set LISTINGBANAO_APP_DIR to your listingbanao folder. Missing: {app_dir}")
        sys.exit(1)
    app_py = app_dir / "app.py"
    if not app_py.exists():
        print(f"app.py not found in {app_dir}")
        sys.exit(1)
    print(f"\nStarting ListingBanao from {app_dir} ...")
    subprocess.run(
        [sys.executable, "-m", "streamlit", "run", str(app_py)],
        cwd=str(app_dir),
        check=False,
    )


def main() -> None:
    cached = load_cached_license()
    if not cached and not prompt_activation():
        sys.exit(1)
    launch_listingbanao()


if __name__ == "__main__":
    main()
