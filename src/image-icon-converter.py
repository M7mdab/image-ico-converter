import os
import webbrowser
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image


APP_NAME = "Image Converter Toolkit"
APP_VERSION = "1.0"
CREATED_BY = "Engineer Mohammad Abbarah"
LINKEDIN_URL = "https://www.linkedin.com/in/mhmd-abbarh/"

APP_ICON = "assets/app_icon.ico"

SUPPORTED_FORMATS = [
    ("Image Files", "*.png *.jpg *.jpeg *.bmp *.webp *.tiff"),
    ("PNG Files", "*.png"),
    ("JPG Files", "*.jpg *.jpeg"),
    ("BMP Files", "*.bmp"),
    ("WEBP Files", "*.webp"),
    ("TIFF Files", "*.tiff"),
]

ICO_SIZES = [
    (16, 16),
    (24, 24),
    (32, 32),
    (48, 48),
    (64, 64),
    (128, 128),
    (256, 256),
]


class ImageIconConverter:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("820x700")
        self.root.resizable(False, False)

        self.files = []
        self.output_folder = ""

        self.set_app_icon()
        self.build_menu()
        self.build_ui()

    def set_app_icon(self):
        if os.path.exists(APP_ICON):
            try:
                self.root.iconbitmap(APP_ICON)
            except Exception:
                pass

    def build_menu(self):
        menubar = tk.Menu(self.root)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Add Images", command=self.add_files)
        file_menu.add_command(label="Choose Output Folder", command=self.choose_output_folder)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="About", command=self.show_about)

        menubar.add_cascade(label="File", menu=file_menu)
        menubar.add_cascade(label="Help", menu=help_menu)

        self.root.config(menu=menubar)

    def build_ui(self):
        tk.Label(
            self.root,
            text=APP_NAME,
            font=("Arial", 20, "bold")
        ).pack(pady=12)

        tk.Label(
            self.root,
            text="Convert PNG / JPG / BMP / WEBP / TIFF to ICO",
            font=("Arial", 11)
        ).pack()

        buttons_frame = tk.Frame(self.root)
        buttons_frame.pack(pady=15)

        tk.Button(
            buttons_frame,
            text="Add Images",
            width=18,
            command=self.add_files
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            buttons_frame,
            text="Clear List",
            width=18,
            command=self.clear_files
        ).grid(row=0, column=1, padx=5)

        tk.Button(
            buttons_frame,
            text="Choose Output Folder",
            width=22,
            command=self.choose_output_folder
        ).grid(row=0, column=2, padx=5)

        self.listbox = tk.Listbox(self.root, width=100, height=10)
        self.listbox.pack(pady=10)

        size_frame = tk.LabelFrame(self.root, text="ICO Sizes")
        size_frame.pack(pady=8)

        self.size_vars = {}

        for index, size in enumerate(ICO_SIZES):
            var = tk.BooleanVar(value=True)
            self.size_vars[size] = var

            tk.Checkbutton(
                size_frame,
                text=f"{size[0]}x{size[1]}",
                variable=var
            ).grid(row=0, column=index, padx=5, pady=5)

        output_mode_frame = tk.LabelFrame(self.root, text="Output Mode")
        output_mode_frame.pack(pady=8)

        self.output_mode = tk.StringVar(value="multi_size_single_file")

        tk.Radiobutton(
            output_mode_frame,
            text="One ICO file contains all selected sizes",
            variable=self.output_mode,
            value="multi_size_single_file"
        ).pack(anchor="w", padx=10, pady=3)

        tk.Radiobutton(
            output_mode_frame,
            text="Separate ICO file for each selected size",
            variable=self.output_mode,
            value="separate_files"
        ).pack(anchor="w", padx=10, pady=3)

        output_frame = tk.Frame(self.root)
        output_frame.pack(pady=5)

        tk.Label(output_frame, text="Output Folder:").pack(side=tk.LEFT)

        self.output_label = tk.Label(
            output_frame,
            text="Same folder as source",
            fg="blue"
        )
        self.output_label.pack(side=tk.LEFT, padx=5)

        self.progress = ttk.Progressbar(
            self.root,
            orient="horizontal",
            length=720,
            mode="determinate"
        )
        self.progress.pack(pady=10)

        self.progress_label = tk.Label(self.root, text="Progress: 0%")
        self.progress_label.pack()

        tk.Button(
            self.root,
             text="Start Convert",
             width=25,
             height=2,
             command=self.convert_files
             ).pack(pady=12)

        self.log = tk.Text(self.root, width=100, height=9)
        self.log.pack(pady=5)

    def add_files(self):
        selected_files = filedialog.askopenfilenames(
            title="Select Images",
            filetypes=SUPPORTED_FORMATS
        )

        for file in selected_files:
            if file not in self.files:
                self.files.append(file)
                self.listbox.insert(tk.END, file)

        if selected_files:
            self.write_log(f"Added {len(selected_files)} file(s).")

    def clear_files(self):
        self.files.clear()
        self.listbox.delete(0, tk.END)
        self.progress["value"] = 0
        self.progress_label.config(text="Progress: 0%")
        self.write_log("File list cleared.")

    def choose_output_folder(self):
        folder = filedialog.askdirectory(title="Choose Output Folder")

        if folder:
            self.output_folder = folder
            self.output_label.config(text=folder)
            self.write_log(f"Output folder selected: {folder}")

    def get_selected_sizes(self):
        return [size for size, var in self.size_vars.items() if var.get()]

    def get_save_folder(self, file_path):
        if self.output_folder:
            return self.output_folder

        return os.path.dirname(file_path)

    def convert_files(self):
        if not self.files:
            messagebox.showwarning("No Files", "Please add image files first.")
            return

        selected_sizes = self.get_selected_sizes()

        if not selected_sizes:
            messagebox.showwarning("No Sizes", "Please select at least one ICO size.")
            return

        total_tasks = len(self.files)
        success_count = 0
        fail_count = 0

        self.progress["maximum"] = total_tasks
        self.progress["value"] = 0

        for index, file_path in enumerate(self.files, start=1):
            try:
                file_name = os.path.basename(file_path)
                name_without_ext = os.path.splitext(file_name)[0]
                save_folder = self.get_save_folder(file_path)

                self.write_log(f"Converting: {file_name}")

                image = Image.open(file_path)

                if image.mode != "RGBA":
                    image = image.convert("RGBA")

                if self.output_mode.get() == "multi_size_single_file":
                    output_path = os.path.join(
                        save_folder,
                        f"{name_without_ext}.ico"
                    )

                    image.save(
                        output_path,
                        format="ICO",
                        sizes=selected_sizes
                    )

                    self.write_log(f"Saved: {output_path}")

                else:
                    for size in selected_sizes:
                        resized_image = image.resize(size, Image.LANCZOS)

                        output_path = os.path.join(
                            save_folder,
                            f"{name_without_ext}_{size[0]}x{size[1]}.ico"
                        )

                        resized_image.save(
                            output_path,
                            format="ICO",
                            sizes=[size]
                        )

                        self.write_log(f"Saved: {output_path}")

                success_count += 1

            except Exception as e:
                self.write_log(f"Failed: {file_path}")
                self.write_log(f"Error: {str(e)}")
                fail_count += 1

            self.update_progress(index, total_tasks)

        messagebox.showinfo(
            "Done",
            f"Conversion finished.\n\nSuccess: {success_count}\nFailed: {fail_count}"
        )

    def update_progress(self, current, total):
        percent = int((current / total) * 100)
        self.progress["value"] = current
        self.progress_label.config(text=f"Progress: {percent}%")
        self.root.update_idletasks()

    def show_about(self):
        about_window = tk.Toplevel(self.root)
        about_window.title("About")
        about_window.geometry("420x260")
        about_window.resizable(False, False)

        if os.path.exists(APP_ICON):
            try:
                about_window.iconbitmap(APP_ICON)
            except Exception:
                pass

        tk.Label(
            about_window,
            text=APP_NAME,
            font=("Arial", 16, "bold")
        ).pack(pady=15)

        tk.Label(
            about_window,
            text=f"Version: {APP_VERSION}",
            font=("Arial", 10)
        ).pack(pady=3)

        tk.Label(
            about_window,
            text=f"Created by: {CREATED_BY}",
            font=("Arial", 11)
        ).pack(pady=8)

        link = tk.Label(
            about_window,
            text="LinkedIn Profile",
            fg="blue",
            cursor="hand2",
            font=("Arial", 11, "underline")
        )
        link.pack(pady=8)
        link.bind("<Button-1>", lambda e: webbrowser.open(LINKEDIN_URL))

        tk.Button(
            about_window,
            text="Close",
            width=12,
            command=about_window.destroy
        ).pack(pady=15)

    def write_log(self, message):
        self.log.insert(tk.END, message + "\n")
        self.log.see(tk.END)


if __name__ == "__main__":
    root = tk.Tk()
    app = ImageIconConverter(root)
    root.mainloop()