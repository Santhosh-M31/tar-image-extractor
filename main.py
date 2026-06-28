import os
import tarfile
import threading
import tkinter as tk
from tkinter import filedialog, ttk, messagebox

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".webp"}


def get_tar_files(source_dir):
    return [
        f for f in os.listdir(source_dir)
        if f.lower().endswith(".tar") and os.path.isfile(os.path.join(source_dir, f))
    ]


def extract_images_from_tar(tar_path, dest_folder):
    extracted = 0
    skipped = 0
    with tarfile.open(tar_path, "r:*") as tf:
        for member in tf.getmembers():
            if not member.isfile():
                continue
            ext = os.path.splitext(member.name)[1].lower()
            if ext not in IMAGE_EXTENSIONS:
                skipped += 1
                continue
            filename = os.path.basename(member.name)
            if not filename:
                continue
            # Avoid name collisions
            dest_path = os.path.join(dest_folder, filename)
            if os.path.exists(dest_path):
                base, extension = os.path.splitext(filename)
                counter = 1
                while os.path.exists(dest_path):
                    dest_path = os.path.join(dest_folder, f"{base}_{counter}{extension}")
                    counter += 1
            f = tf.extractfile(member)
            if f is None:
                continue
            with open(dest_path, "wb") as out:
                out.write(f.read())
            extracted += 1
    return extracted, skipped


def run_extraction(source_dir, dest_dir, log_callback, progress_callback, done_callback):
    tar_files = get_tar_files(source_dir)
    total = len(tar_files)
    if total == 0:
        log_callback("No .tar files found in source folder.")
        done_callback(False)
        return

    log_callback(f"Found {total} tar file(s). Starting extraction...\n")
    errors = []

    for i, tar_name in enumerate(tar_files, 1):
        folder_name = os.path.splitext(tar_name)[0]
        dest_folder = os.path.join(dest_dir, folder_name)
        os.makedirs(dest_folder, exist_ok=True)
        tar_path = os.path.join(source_dir, tar_name)
        try:
            extracted, skipped = extract_images_from_tar(tar_path, dest_folder)
            log_callback(f"[{i}/{total}] {tar_name} → {extracted} image(s) extracted, {skipped} non-image file(s) skipped")
        except Exception as e:
            msg = f"[{i}/{total}] ERROR processing {tar_name}: {e}"
            log_callback(msg)
            errors.append(msg)
        progress_callback(i / total * 100)

    log_callback(f"\nDone. {total} tar file(s) processed. {len(errors)} error(s).")
    done_callback(len(errors) == 0)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Tar Image Extractor")
        self.resizable(False, False)
        self._build_ui()

    def _build_ui(self):
        pad = {"padx": 10, "pady": 6}

        # Source
        tk.Label(self, text="Source Folder (contains .tar files):", anchor="w").grid(row=0, column=0, columnspan=2, sticky="w", **pad)
        self.source_var = tk.StringVar()
        tk.Entry(self, textvariable=self.source_var, width=55).grid(row=1, column=0, padx=(10, 4), pady=2, sticky="ew")
        tk.Button(self, text="Browse", command=self._browse_source).grid(row=1, column=1, padx=(0, 10), pady=2)

        # Destination
        tk.Label(self, text="Destination Folder (extracted images go here):", anchor="w").grid(row=2, column=0, columnspan=2, sticky="w", **pad)
        self.dest_var = tk.StringVar()
        tk.Entry(self, textvariable=self.dest_var, width=55).grid(row=3, column=0, padx=(10, 4), pady=2, sticky="ew")
        tk.Button(self, text="Browse", command=self._browse_dest).grid(row=3, column=1, padx=(0, 10), pady=2)

        # Extract button
        self.extract_btn = tk.Button(self, text="Extract Images", command=self._start, bg="#2563eb", fg="white", font=("Segoe UI", 10, "bold"), padx=12, pady=4)
        self.extract_btn.grid(row=4, column=0, columnspan=2, pady=(14, 6))

        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress = ttk.Progressbar(self, variable=self.progress_var, maximum=100, length=480)
        self.progress.grid(row=5, column=0, columnspan=2, padx=10, pady=4)

        # Log box
        tk.Label(self, text="Log:", anchor="w").grid(row=6, column=0, columnspan=2, sticky="w", padx=10)
        frame = tk.Frame(self)
        frame.grid(row=7, column=0, columnspan=2, padx=10, pady=(0, 10))
        self.log_box = tk.Text(frame, height=16, width=70, state="disabled", bg="#f1f5f9", font=("Consolas", 9))
        scrollbar = tk.Scrollbar(frame, command=self.log_box.yview)
        self.log_box.configure(yscrollcommand=scrollbar.set)
        self.log_box.pack(side="left")
        scrollbar.pack(side="right", fill="y")

    def _browse_source(self):
        path = filedialog.askdirectory(title="Select Source Folder")
        if path:
            self.source_var.set(path)

    def _browse_dest(self):
        path = filedialog.askdirectory(title="Select Destination Folder")
        if path:
            self.dest_var.set(path)

    def _log(self, message):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", message + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def _set_progress(self, value):
        self.progress_var.set(value)
        self.update_idletasks()

    def _start(self):
        source = self.source_var.get().strip()
        dest = self.dest_var.get().strip()

        if not source or not os.path.isdir(source):
            messagebox.showerror("Error", "Please select a valid source folder.")
            return
        if not dest:
            messagebox.showerror("Error", "Please select a destination folder.")
            return

        os.makedirs(dest, exist_ok=True)
        self.extract_btn.configure(state="disabled")
        self.progress_var.set(0)
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")

        def done(success):
            self.extract_btn.configure(state="normal")
            if success:
                messagebox.showinfo("Complete", "Extraction finished successfully!")
            else:
                messagebox.showwarning("Complete with errors", "Extraction finished with some errors. Check the log.")

        threading.Thread(
            target=run_extraction,
            args=(source, dest, self._log, self._set_progress, done),
            daemon=True
        ).start()


if __name__ == "__main__":
    app = App()
    app.mainloop()
