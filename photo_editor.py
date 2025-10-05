import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk, ImageFilter, ImageEnhance
import os

class PhotoEditor:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Simple Photo Editor")
        self.root.geometry("800x600")
        
        self.original_image = None
        self.current_image = None
        self.photo_label = None
        
        self.create_widgets()
    
    def create_widgets(self):
        # Menu Frame
        menu_frame = tk.Frame(self.root)
        menu_frame.pack(pady=10)
        
        tk.Button(menu_frame, text="Open Image", command=self.open_image).pack(side=tk.LEFT, padx=5)
        tk.Button(menu_frame, text="Save Image", command=self.save_image).pack(side=tk.LEFT, padx=5)
        tk.Button(menu_frame, text="Reset", command=self.reset_image).pack(side=tk.LEFT, padx=5)
        
        # Effects Frame
        effects_frame = tk.Frame(self.root)
        effects_frame.pack(pady=10)
        
        tk.Button(effects_frame, text="Blur", command=self.blur_image).pack(side=tk.LEFT, padx=5)
        tk.Button(effects_frame, text="Sharpen", command=self.sharpen_image).pack(side=tk.LEFT, padx=5)
        tk.Button(effects_frame, text="Black & White", command=self.grayscale_image).pack(side=tk.LEFT, padx=5)
        
        # Brightness/Contrast Frame
        adjust_frame = tk.Frame(self.root)
        adjust_frame.pack(pady=10)
        
        tk.Label(adjust_frame, text="Brightness:").pack(side=tk.LEFT)
        self.brightness_scale = tk.Scale(adjust_frame, from_=0.5, to=2.0, resolution=0.1, orient=tk.HORIZONTAL, command=self.adjust_brightness)
        self.brightness_scale.set(1.0)
        self.brightness_scale.pack(side=tk.LEFT, padx=5)
        
        tk.Label(adjust_frame, text="Contrast:").pack(side=tk.LEFT)
        self.contrast_scale = tk.Scale(adjust_frame, from_=0.5, to=2.0, resolution=0.1, orient=tk.HORIZONTAL, command=self.adjust_contrast)
        self.contrast_scale.set(1.0)
        self.contrast_scale.pack(side=tk.LEFT, padx=5)
        
        # Image Display Frame
        self.image_frame = tk.Frame(self.root, bg="gray")
        self.image_frame.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        
        self.canvas = tk.Canvas(self.image_frame, bg="white")
        self.canvas.pack(expand=True, fill=tk.BOTH)
    
    def open_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff")]
        )
        if file_path:
            try:
                self.original_image = Image.open(file_path)
                self.current_image = self.original_image.copy()
                self.display_image()
                self.brightness_scale.set(1.0)
                self.contrast_scale.set(1.0)
            except Exception as e:
                messagebox.showerror("Error", f"Could not open image: {str(e)}")
    
    def display_image(self):
        if self.current_image:
            # Resize image to fit canvas
            canvas_width = self.canvas.winfo_width()
            canvas_height = self.canvas.winfo_height()
            
            if canvas_width > 1 and canvas_height > 1:
                img_copy = self.current_image.copy()
                img_copy.thumbnail((canvas_width-20, canvas_height-20), Image.Resampling.LANCZOS)
                
                self.photo = ImageTk.PhotoImage(img_copy)
                self.canvas.delete("all")
                self.canvas.create_image(canvas_width//2, canvas_height//2, image=self.photo)
    
    def save_image(self):
        if self.current_image:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg"), ("All files", "*.*")]
            )
            if file_path:
                try:
                    self.current_image.save(file_path)
                    messagebox.showinfo("Success", "Image saved successfully!")
                except Exception as e:
                    messagebox.showerror("Error", f"Could not save image: {str(e)}")
    
    def reset_image(self):
        if self.original_image:
            self.current_image = self.original_image.copy()
            self.display_image()
            self.brightness_scale.set(1.0)
            self.contrast_scale.set(1.0)
    
    def blur_image(self):
        if self.current_image:
            self.current_image = self.current_image.filter(ImageFilter.BLUR)
            self.display_image()
    
    def sharpen_image(self):
        if self.current_image:
            self.current_image = self.current_image.filter(ImageFilter.SHARPEN)
            self.display_image()
    
    def grayscale_image(self):
        if self.current_image:
            self.current_image = self.current_image.convert("L").convert("RGB")
            self.display_image()
    
    def adjust_brightness(self, value):
        if self.original_image:
            enhancer = ImageEnhance.Brightness(self.original_image)
            self.current_image = enhancer.enhance(float(value))
            contrast_value = self.contrast_scale.get()
            if contrast_value != 1.0:
                enhancer = ImageEnhance.Contrast(self.current_image)
                self.current_image = enhancer.enhance(contrast_value)
            self.display_image()
    
    def adjust_contrast(self, value):
        if self.original_image:
            brightness_value = self.brightness_scale.get()
            if brightness_value != 1.0:
                enhancer = ImageEnhance.Brightness(self.original_image)
                temp_image = enhancer.enhance(brightness_value)
            else:
                temp_image = self.original_image
            
            enhancer = ImageEnhance.Contrast(temp_image)
            self.current_image = enhancer.enhance(float(value))
            self.display_image()
    
    def run(self):
        self.root.after(100, self.display_image)  # Initial display setup
        self.root.mainloop()

if __name__ == "__main__":
    editor = PhotoEditor()
    editor.run()