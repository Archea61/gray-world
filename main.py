import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import cv2
import numpy as np

MAX_WIDTH = 1280
MAX_HEIGHT = 720

class GrayWorldApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Gray World Image Processor")

        self.original_img_cv = None
        self.processed_img_cv = None
        self.display_img = None
        self.is_processed_displayed = False

        # Кнопки
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=5)

        tk.Button(btn_frame, text="Загрузить изображение", command=self.load_image).pack(side=tk.LEFT, padx=5)
        self.process_button = tk.Button(btn_frame, text="Применить 'Серый мир'", command=self.apply_gray_world, state=tk.DISABLED)
        self.process_button.pack(side=tk.LEFT, padx=5)
        self.save_button = tk.Button(btn_frame, text="Сохранить", command=self.save_image, state=tk.DISABLED)
        self.save_button.pack(side=tk.LEFT, padx=5)

        self.compare_button = tk.Button(btn_frame, text="Сравнить (зажми)", state=tk.DISABLED)
        self.compare_button.pack(side=tk.LEFT, padx=5)
        self.compare_button.bind("<ButtonPress>", self.show_original_temp)
        self.compare_button.bind("<ButtonRelease>", self.show_processed)

        # Холст для изображения
        self.canvas = tk.Canvas(root, bg="gray", width=MAX_WIDTH, height=MAX_HEIGHT)
        self.canvas.pack()

        self.image_on_canvas = None

    def load_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Изображения", "*.png *.jpg *.jpeg *.bmp")])
        if file_path:
            img_bgr = cv2.imread(file_path)
            self.original_img_cv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
            self.processed_img_cv = None
            self.is_processed_displayed = False
            self.update_display(self.original_img_cv)
            self.process_button.config(state=tk.NORMAL)
            self.compare_button.config(state=tk.DISABLED)
            self.save_button.config(state=tk.DISABLED)

    def apply_gray_world(self):
        if self.original_img_cv is None:
            return

        img = self.original_img_cv.astype(np.float32)
        mean_r, mean_g, mean_b = np.mean(img[:, :, 0]), np.mean(img[:, :, 1]), np.mean(img[:, :, 2])
        mean_gray = (mean_r + mean_g + mean_b) / 3

        img[:, :, 0] *= mean_gray / mean_r
        img[:, :, 1] *= mean_gray / mean_g
        img[:, :, 2] *= mean_gray / mean_b

        img = np.clip(img, 0, 255).astype(np.uint8)
        self.processed_img_cv = img
        self.is_processed_displayed = True
        self.update_display(self.processed_img_cv)

        self.compare_button.config(state=tk.NORMAL)
        self.save_button.config(state=tk.NORMAL)

    def update_display(self, img_cv):
        # Масштабирование
        img_pil = Image.fromarray(img_cv)
        img_pil = self.resize_to_fit(img_pil)

        self.display_img = ImageTk.PhotoImage(img_pil)
        self.canvas.delete("all")
        self.image_on_canvas = self.canvas.create_image(0, 0, anchor="nw", image=self.display_img)

    def resize_to_fit(self, img_pil):
        w, h = img_pil.size
        scale = min(MAX_WIDTH / w, MAX_HEIGHT / h, 1.0)
        new_w, new_h = int(w * scale), int(h * scale)
        return img_pil.resize((new_w, new_h), Image.LANCZOS)

    def save_image(self):
        if self.processed_img_cv is not None:
            file_path = filedialog.asksaveasfilename(defaultextension=".png",
                                                     filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"), ("BMP", "*.bmp")])
            if file_path:
                cv2.imwrite(file_path, cv2.cvtColor(self.processed_img_cv, cv2.COLOR_RGB2BGR))
                messagebox.showinfo("Сохранено", f"Файл сохранён:\n{file_path}")

    def show_original_temp(self, event):
        if self.original_img_cv is not None and self.processed_img_cv is not None:
            self.update_display(self.original_img_cv)

    def show_processed(self, event):
        if self.processed_img_cv is not None:
            self.update_display(self.processed_img_cv)

if __name__ == "__main__":
    root = tk.Tk()
    app = GrayWorldApp(root)
    root.mainloop()
