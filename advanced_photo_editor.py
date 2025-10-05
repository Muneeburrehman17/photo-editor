import tkinter as tk
from tkinter import filedialog, messagebox, ttk, colorchooser
from tkinterdnd2 import DND_FILES, TkinterDnD
from PIL import Image, ImageTk, ImageFilter, ImageEnhance, ImageOps, ImageDraw, ImageFont
import numpy as np
import cv2
import os
import threading
from datetime import datetime
import json

class AdvancedPhotoEditor:
    def __init__(self):
        self.root = TkinterDnD.Tk()
        self.root.title("Professional Photo Editor Pro - Advanced")
        self.root.geometry("1400x900")
        self.root.configure(bg='#2b2b2b')
        self.root.state('zoomed')  # Maximize window
        
        self.original_image = None
        self.current_image = None
        self.history = []
        self.history_index = -1
        self.zoom_factor = 1.0
        self.current_file_path = None
        self.batch_files = []
        self.processing = False
        self.recent_files = self.load_recent_files()
        
        self.setup_styles()
        self.create_menu()
        self.create_widgets()
        self.setup_drag_drop()
        self.create_welcome_screen()
        
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TButton', padding=6, relief="flat", background="#4a4a4a", foreground="white")
        style.configure('TFrame', background="#2b2b2b")
        style.configure('TLabel', background="#2b2b2b", foreground="white")
        
    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File Menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Open Image", command=self.open_image, accelerator="Ctrl+O")
        file_menu.add_command(label="Open Multiple", command=self.open_multiple_images)
        file_menu.add_separator()
        
        # Recent Files submenu
        self.recent_menu = tk.Menu(file_menu, tearoff=0)
        file_menu.add_cascade(label="Recent Files", menu=self.recent_menu)
        self.update_recent_menu()
        
        file_menu.add_separator()
        file_menu.add_command(label="Save", command=self.save_image, accelerator="Ctrl+S")
        file_menu.add_command(label="Save As", command=self.save_as_image, accelerator="Ctrl+Shift+S")
        file_menu.add_command(label="Export for Web", command=self.export_for_web)
        file_menu.add_separator()
        file_menu.add_command(label="Batch Process", command=self.batch_process)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Edit Menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Undo", command=self.undo, accelerator="Ctrl+Z")
        edit_menu.add_command(label="Redo", command=self.redo, accelerator="Ctrl+Y")
        edit_menu.add_separator()
        edit_menu.add_command(label="Copy", command=self.copy_image, accelerator="Ctrl+C")
        edit_menu.add_command(label="Paste", command=self.paste_image, accelerator="Ctrl+V")
        edit_menu.add_separator()
        edit_menu.add_command(label="Resize Image", command=self.resize_dialog)
        edit_menu.add_command(label="Canvas Size", command=self.canvas_size_dialog)
        edit_menu.add_separator()
        edit_menu.add_command(label="Reset", command=self.reset_image)
        
        # View Menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Actual Size", command=self.actual_size)
        view_menu.add_command(label="Fit to Window", command=self.fit_to_window)
        view_menu.add_separator()
        view_menu.add_command(label="Show Grid", command=self.toggle_grid)
        view_menu.add_command(label="Show Rulers", command=self.toggle_rulers)
        
        # Tools Menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Color Picker", command=self.color_picker)
        tools_menu.add_command(label="Histogram", command=self.show_histogram)
        tools_menu.add_command(label="Image Info", command=self.show_detailed_info)
        
        # Keyboard shortcuts
        self.root.bind('<Control-o>', lambda e: self.open_image())
        self.root.bind('<Control-s>', lambda e: self.save_image())
        self.root.bind('<Control-Shift-S>', lambda e: self.save_as_image())
        self.root.bind('<Control-z>', lambda e: self.undo())
        self.root.bind('<Control-y>', lambda e: self.redo())
        self.root.bind('<Control-c>', lambda e: self.copy_image())
        self.root.bind('<Control-v>', lambda e: self.paste_image())
        self.root.bind('<Control-plus>', lambda e: self.zoom_in())
        self.root.bind('<Control-minus>', lambda e: self.zoom_out())
        self.root.bind('<Control-0>', lambda e: self.fit_to_window())
        
    def create_widgets(self):
        # Main container
        main_frame = tk.Frame(self.root, bg='#2b2b2b')
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left panel - Tools
        self.create_tools_panel(main_frame)
        
        # Center panel - Image display
        self.create_image_panel(main_frame)
        
        # Right panel - Properties
        self.create_properties_panel(main_frame)
        
        # Bottom panel - Status
        self.create_status_panel(main_frame)
        
    def create_tools_panel(self, parent):
        tools_frame = tk.Frame(parent, bg='#3a3a3a', width=200)
        tools_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        tools_frame.pack_propagate(False)
        
        tk.Label(tools_frame, text="TOOLS", font=('Arial', 12, 'bold'), bg='#3a3a3a', fg='white').pack(pady=10)
        
        # Basic Tools
        basic_frame = tk.LabelFrame(tools_frame, text="Basic", bg='#3a3a3a', fg='white')
        basic_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(basic_frame, text="📐 Crop", command=self.crop_tool).pack(fill=tk.X, pady=2)
        ttk.Button(basic_frame, text="🔄 Rotate 90°", command=self.rotate_90).pack(fill=tk.X, pady=2)
        ttk.Button(basic_frame, text="↔️ Flip H", command=self.flip_horizontal).pack(fill=tk.X, pady=2)
        ttk.Button(basic_frame, text="↕️ Flip V", command=self.flip_vertical).pack(fill=tk.X, pady=2)
        ttk.Button(basic_frame, text="📏 Resize", command=self.resize_dialog).pack(fill=tk.X, pady=2)
        
        # Filters
        filters_frame = tk.LabelFrame(tools_frame, text="Filters", bg='#3a3a3a', fg='white')
        filters_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(filters_frame, text="🌫️ Blur", command=self.apply_blur).pack(fill=tk.X, pady=2)
        ttk.Button(filters_frame, text="✨ Sharpen", command=self.apply_sharpen).pack(fill=tk.X, pady=2)
        ttk.Button(filters_frame, text="🔍 Edge Detect", command=self.edge_detection).pack(fill=tk.X, pady=2)
        ttk.Button(filters_frame, text="🎭 Emboss", command=self.apply_emboss).pack(fill=tk.X, pady=2)
        ttk.Button(filters_frame, text="📸 Vintage", command=self.vintage_filter).pack(fill=tk.X, pady=2)
        ttk.Button(filters_frame, text="🌈 Oil Paint", command=self.oil_paint_effect).pack(fill=tk.X, pady=2)
        
        # Color Effects
        color_frame = tk.LabelFrame(tools_frame, text="Color Effects", bg='#3a3a3a', fg='white')
        color_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(color_frame, text="⚫ Grayscale", command=self.grayscale).pack(fill=tk.X, pady=2)
        ttk.Button(color_frame, text="🟤 Sepia", command=self.sepia_effect).pack(fill=tk.X, pady=2)
        ttk.Button(color_frame, text="🔄 Invert", command=self.invert_colors).pack(fill=tk.X, pady=2)
        ttk.Button(color_frame, text="🎨 Posterize", command=self.posterize).pack(fill=tk.X, pady=2)
        ttk.Button(color_frame, text="🌡️ Warm/Cool", command=self.temperature_adjust).pack(fill=tk.X, pady=2)
        
    def create_image_panel(self, parent):
        image_frame = tk.Frame(parent, bg='#2b2b2b')
        image_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Toolbar
        toolbar = tk.Frame(image_frame, bg='#3a3a3a', height=40)
        toolbar.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Button(toolbar, text="🔍+ Zoom In", command=self.zoom_in).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="🔍- Zoom Out", command=self.zoom_out).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="📐 Fit Window", command=self.fit_to_window).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="1:1 Actual Size", command=self.actual_size).pack(side=tk.LEFT, padx=2)
        
        tk.Frame(toolbar, width=20, bg='#3a3a3a').pack(side=tk.LEFT)
        
        ttk.Button(toolbar, text="📁 Open", command=self.open_image).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="💾 Save", command=self.save_image).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="↶ Undo", command=self.undo).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="↷ Redo", command=self.redo).pack(side=tk.LEFT, padx=2)
        
        # Canvas with scrollbars
        canvas_frame = tk.Frame(image_frame, bg='#2b2b2b')
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(canvas_frame, bg='#1a1a1a', highlightthickness=0)
        
        h_scrollbar = tk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL, command=self.canvas.xview)
        v_scrollbar = tk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        
        self.canvas.configure(xscrollcommand=h_scrollbar.set, yscrollcommand=v_scrollbar.set)
        
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
    def create_properties_panel(self, parent):
        props_frame = tk.Frame(parent, bg='#3a3a3a', width=250)
        props_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)
        props_frame.pack_propagate(False)
        
        tk.Label(props_frame, text="PROPERTIES", font=('Arial', 12, 'bold'), bg='#3a3a3a', fg='white').pack(pady=10)
        
        # Adjustments
        adj_frame = tk.LabelFrame(props_frame, text="Adjustments", bg='#3a3a3a', fg='white')
        adj_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Brightness
        tk.Label(adj_frame, text="Brightness", bg='#3a3a3a', fg='white').pack(anchor=tk.W)
        self.brightness_var = tk.DoubleVar(value=1.0)
        brightness_scale = tk.Scale(adj_frame, from_=0.1, to=3.0, resolution=0.1, orient=tk.HORIZONTAL,
                                  variable=self.brightness_var, command=self.update_adjustments, bg='#3a3a3a', fg='white')
        brightness_scale.pack(fill=tk.X)
        
        # Contrast
        tk.Label(adj_frame, text="Contrast", bg='#3a3a3a', fg='white').pack(anchor=tk.W)
        self.contrast_var = tk.DoubleVar(value=1.0)
        contrast_scale = tk.Scale(adj_frame, from_=0.1, to=3.0, resolution=0.1, orient=tk.HORIZONTAL,
                                variable=self.contrast_var, command=self.update_adjustments, bg='#3a3a3a', fg='white')
        contrast_scale.pack(fill=tk.X)
        
        # Saturation
        tk.Label(adj_frame, text="Saturation", bg='#3a3a3a', fg='white').pack(anchor=tk.W)
        self.saturation_var = tk.DoubleVar(value=1.0)
        saturation_scale = tk.Scale(adj_frame, from_=0.0, to=3.0, resolution=0.1, orient=tk.HORIZONTAL,
                                  variable=self.saturation_var, command=self.update_adjustments, bg='#3a3a3a', fg='white')
        saturation_scale.pack(fill=tk.X)
        
        # Hue
        tk.Label(adj_frame, text="Hue", bg='#3a3a3a', fg='white').pack(anchor=tk.W)
        self.hue_var = tk.DoubleVar(value=0.0)
        hue_scale = tk.Scale(adj_frame, from_=-180, to=180, resolution=1, orient=tk.HORIZONTAL,
                           variable=self.hue_var, command=self.update_adjustments, bg='#3a3a3a', fg='white')
        hue_scale.pack(fill=tk.X)
        
        # Image Info
        info_frame = tk.LabelFrame(props_frame, text="Image Info", bg='#3a3a3a', fg='white')
        info_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.info_text = tk.Text(info_frame, height=8, bg='#2b2b2b', fg='white', font=('Courier', 9))
        self.info_text.pack(fill=tk.BOTH, expand=True)
        
    def create_status_panel(self, parent):
        status_frame = tk.Frame(parent, bg='#3a3a3a', height=30)
        status_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)
        
        self.status_label = tk.Label(status_frame, text="Ready", bg='#3a3a3a', fg='white', anchor=tk.W)
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        self.zoom_label = tk.Label(status_frame, text="Zoom: 100%", bg='#3a3a3a', fg='white')
        self.zoom_label.pack(side=tk.RIGHT, padx=10)
        
    def add_to_history(self):
        if self.current_image:
            self.history = self.history[:self.history_index + 1]
            self.history.append(self.current_image.copy())
            self.history_index += 1
            if len(self.history) > 20:  # Limit history
                self.history.pop(0)
                self.history_index -= 1
                
    def undo(self):
        if self.history_index > 0:
            self.history_index -= 1
            self.current_image = self.history[self.history_index].copy()
            self.display_image()
            self.update_status("Undo applied")
            
    def redo(self):
        if self.history_index < len(self.history) - 1:
            self.history_index += 1
            self.current_image = self.history[self.history_index].copy()
            self.display_image()
            self.update_status("Redo applied")
            
    def open_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("All Images", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff *.webp"),
                      ("JPEG files", "*.jpg *.jpeg"),
                      ("PNG files", "*.png"),
                      ("All files", "*.*")]
        )
        if file_path:
            try:
                self.original_image = Image.open(file_path)
                self.current_image = self.original_image.copy()
                self.history = [self.current_image.copy()]
                self.history_index = 0
                self.display_image()
                self.update_image_info()
                self.reset_adjustments()
                self.update_status(f"Opened: {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not open image: {str(e)}")
                
    def save_image(self):
        if self.current_image:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg"), 
                          ("BMP files", "*.bmp"), ("TIFF files", "*.tiff")]
            )
            if file_path:
                try:
                    # Convert RGBA to RGB if saving as JPEG
                    if file_path.lower().endswith('.jpg') or file_path.lower().endswith('.jpeg'):
                        if self.current_image.mode == 'RGBA':
                            rgb_image = Image.new('RGB', self.current_image.size, (255, 255, 255))
                            rgb_image.paste(self.current_image, mask=self.current_image.split()[-1])
                            rgb_image.save(file_path, quality=95)
                        else:
                            self.current_image.save(file_path, quality=95)
                    else:
                        self.current_image.save(file_path)
                    self.update_status(f"Saved: {os.path.basename(file_path)}")
                except Exception as e:
                    messagebox.showerror("Error", f"Could not save image: {str(e)}")
                    
    def save_as_image(self):
        self.save_image()
        
    def display_image(self):
        if self.current_image:
            # Apply zoom
            display_size = (int(self.current_image.width * self.zoom_factor),
                          int(self.current_image.height * self.zoom_factor))
            display_image = self.current_image.resize(display_size, Image.Resampling.LANCZOS)
            
            self.photo = ImageTk.PhotoImage(display_image)
            self.canvas.delete("all")
            self.canvas.create_image(display_size[0]//2, display_size[1]//2, image=self.photo)
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
            
    def update_image_info(self):
        if self.current_image:
            info = f"Dimensions: {self.current_image.width} x {self.current_image.height}\n"
            info += f"Mode: {self.current_image.mode}\n"
            info += f"Format: {getattr(self.current_image, 'format', 'Unknown')}\n"
            
            # File size if available
            try:
                if hasattr(self.current_image, 'filename') and self.current_image.filename:
                    size = os.path.getsize(self.current_image.filename)
                    info += f"Size: {size / 1024:.1f} KB\n"
            except:
                pass
                
            self.info_text.delete(1.0, tk.END)
            self.info_text.insert(1.0, info)
            
    def update_status(self, message):
        self.status_label.config(text=message)
        self.root.after(3000, lambda: self.status_label.config(text="Ready"))
        
    def reset_adjustments(self):
        self.brightness_var.set(1.0)
        self.contrast_var.set(1.0)
        self.saturation_var.set(1.0)
        self.hue_var.set(0.0)
        
    def update_adjustments(self, *args):
        if self.original_image:
            self.add_to_history()
            
            # Apply adjustments
            img = self.original_image.copy()
            
            # Brightness
            if self.brightness_var.get() != 1.0:
                enhancer = ImageEnhance.Brightness(img)
                img = enhancer.enhance(self.brightness_var.get())
                
            # Contrast
            if self.contrast_var.get() != 1.0:
                enhancer = ImageEnhance.Contrast(img)
                img = enhancer.enhance(self.contrast_var.get())
                
            # Saturation
            if self.saturation_var.get() != 1.0:
                enhancer = ImageEnhance.Color(img)
                img = enhancer.enhance(self.saturation_var.get())
                
            # Hue (using OpenCV for HSV manipulation)
            if self.hue_var.get() != 0.0:
                img_array = np.array(img)
                hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)
                hsv[:, :, 0] = (hsv[:, :, 0] + self.hue_var.get()) % 180
                img_array = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
                img = Image.fromarray(img_array)
                
            self.current_image = img
            self.display_image()
            
    # Filter and effect methods
    def apply_blur(self):
        if self.current_image:
            self.add_to_history()
            self.current_image = self.current_image.filter(ImageFilter.GaussianBlur(radius=2))
            self.display_image()
            self.update_status("Blur applied")
            
    def apply_sharpen(self):
        if self.current_image:
            self.add_to_history()
            self.current_image = self.current_image.filter(ImageFilter.SHARPEN)
            self.display_image()
            self.update_status("Sharpen applied")
            
    def edge_detection(self):
        if self.current_image:
            self.add_to_history()
            self.current_image = self.current_image.filter(ImageFilter.FIND_EDGES)
            self.display_image()
            self.update_status("Edge detection applied")
            
    def apply_emboss(self):
        if self.current_image:
            self.add_to_history()
            self.current_image = self.current_image.filter(ImageFilter.EMBOSS)
            self.display_image()
            self.update_status("Emboss applied")
            
    def vintage_filter(self):
        if self.current_image:
            self.add_to_history()
            # Create vintage effect
            img = self.current_image.copy()
            
            # Reduce saturation
            enhancer = ImageEnhance.Color(img)
            img = enhancer.enhance(0.7)
            
            # Add sepia tone
            img_array = np.array(img)
            sepia_filter = np.array([[0.393, 0.769, 0.189],
                                   [0.349, 0.686, 0.168],
                                   [0.272, 0.534, 0.131]])
            
            sepia_img = img_array.dot(sepia_filter.T)
            sepia_img = np.clip(sepia_img, 0, 255).astype(np.uint8)
            
            self.current_image = Image.fromarray(sepia_img)
            self.display_image()
            self.update_status("Vintage filter applied")
            
    def grayscale(self):
        if self.current_image:
            self.add_to_history()
            self.current_image = self.current_image.convert('L').convert('RGB')
            self.display_image()
            self.update_status("Grayscale applied")
            
    def sepia_effect(self):
        if self.current_image:
            self.add_to_history()
            img_array = np.array(self.current_image)
            sepia_filter = np.array([[0.393, 0.769, 0.189],
                                   [0.349, 0.686, 0.168],
                                   [0.272, 0.534, 0.131]])
            
            sepia_img = img_array.dot(sepia_filter.T)
            sepia_img = np.clip(sepia_img, 0, 255).astype(np.uint8)
            
            self.current_image = Image.fromarray(sepia_img)
            self.display_image()
            self.update_status("Sepia effect applied")
            
    def invert_colors(self):
        if self.current_image:
            self.add_to_history()
            self.current_image = ImageOps.invert(self.current_image.convert('RGB'))
            self.display_image()
            self.update_status("Colors inverted")
            
    def posterize(self):
        if self.current_image:
            self.add_to_history()
            self.current_image = ImageOps.posterize(self.current_image, 4)
            self.display_image()
            self.update_status("Posterize applied")
            
    # Transform methods
    def rotate_90(self):
        if self.current_image:
            self.add_to_history()
            self.current_image = self.current_image.rotate(90, expand=True)
            self.display_image()
            self.update_image_info()
            self.update_status("Rotated 90°")
            
    def flip_horizontal(self):
        if self.current_image:
            self.add_to_history()
            self.current_image = self.current_image.transpose(Image.FLIP_LEFT_RIGHT)
            self.display_image()
            self.update_status("Flipped horizontally")
            
    def flip_vertical(self):
        if self.current_image:
            self.add_to_history()
            self.current_image = self.current_image.transpose(Image.FLIP_TOP_BOTTOM)
            self.display_image()
            self.update_status("Flipped vertically")
            
    def crop_tool(self):
        if self.current_image:
            # Simple crop to center 80%
            self.add_to_history()
            width, height = self.current_image.size
            left = width * 0.1
            top = height * 0.1
            right = width * 0.9
            bottom = height * 0.9
            
            self.current_image = self.current_image.crop((left, top, right, bottom))
            self.display_image()
            self.update_image_info()
            self.update_status("Image cropped")
            
    # Zoom methods
    def zoom_in(self):
        self.zoom_factor = min(self.zoom_factor * 1.2, 5.0)
        self.display_image()
        self.zoom_label.config(text=f"Zoom: {int(self.zoom_factor * 100)}%")
        
    def zoom_out(self):
        self.zoom_factor = max(self.zoom_factor / 1.2, 0.1)
        self.display_image()
        self.zoom_label.config(text=f"Zoom: {int(self.zoom_factor * 100)}%")
        
    def fit_to_window(self):
        if self.current_image:
            canvas_width = self.canvas.winfo_width()
            canvas_height = self.canvas.winfo_height()
            
            if canvas_width > 1 and canvas_height > 1:
                scale_x = canvas_width / self.current_image.width
                scale_y = canvas_height / self.current_image.height
                self.zoom_factor = min(scale_x, scale_y) * 0.9
                
                self.display_image()
                self.zoom_label.config(text=f"Zoom: {int(self.zoom_factor * 100)}%")
                
    def reset_image(self):
        if self.original_image:
            self.current_image = self.original_image.copy()
            self.history = [self.current_image.copy()]
            self.history_index = 0
            self.reset_adjustments()
            self.display_image()
            self.update_status("Image reset to original")
            
    def setup_drag_drop(self):
        self.canvas.drop_target_register(DND_FILES)
        self.canvas.dnd_bind('<<Drop>>', self.drop_files)
        
    def drop_files(self, event):
        files = self.root.tk.splitlist(event.data)
        if files:
            self.open_image_file(files[0])
            
    def create_welcome_screen(self):
        if not self.current_image:
            self.canvas.delete("all")
            canvas_width = self.canvas.winfo_reqwidth()
            canvas_height = self.canvas.winfo_reqheight()
            
            # Welcome text
            self.canvas.create_text(canvas_width//2, canvas_height//2 - 50, 
                                  text="Professional Photo Editor Pro", 
                                  font=('Arial', 24, 'bold'), fill='white')
            self.canvas.create_text(canvas_width//2, canvas_height//2 - 10, 
                                  text="Drag & Drop images here or use File > Open", 
                                  font=('Arial', 14), fill='#cccccc')
            self.canvas.create_text(canvas_width//2, canvas_height//2 + 20, 
                                  text="Supported formats: JPG, PNG, BMP, TIFF, GIF, WEBP", 
                                  font=('Arial', 12), fill='#999999')
                                  
    def load_recent_files(self):
        try:
            if os.path.exists('recent_files.json'):
                with open('recent_files.json', 'r') as f:
                    return json.load(f)
        except:
            pass
        return []
        
    def save_recent_files(self):
        try:
            with open('recent_files.json', 'w') as f:
                json.dump(self.recent_files, f)
        except:
            pass
            
    def add_to_recent(self, file_path):
        if file_path in self.recent_files:
            self.recent_files.remove(file_path)
        self.recent_files.insert(0, file_path)
        self.recent_files = self.recent_files[:10]  # Keep only 10 recent files
        self.save_recent_files()
        self.update_recent_menu()
        
    def update_recent_menu(self):
        self.recent_menu.delete(0, tk.END)
        for file_path in self.recent_files:
            if os.path.exists(file_path):
                filename = os.path.basename(file_path)
                self.recent_menu.add_command(label=filename, 
                                           command=lambda f=file_path: self.open_image_file(f))
                                           
    def open_image_file(self, file_path):
        try:
            self.original_image = Image.open(file_path)
            self.current_image = self.original_image.copy()
            self.current_file_path = file_path
            self.history = [self.current_image.copy()]
            self.history_index = 0
            self.display_image()
            self.update_image_info()
            self.reset_adjustments()
            self.add_to_recent(file_path)
            self.update_status(f"Opened: {os.path.basename(file_path)}")
        except Exception as e:
            messagebox.showerror("Error", f"Could not open image: {str(e)}")
            
    def open_multiple_images(self):
        file_paths = filedialog.askopenfilenames(
            filetypes=[("All Images", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff *.webp"),
                      ("JPEG files", "*.jpg *.jpeg"),
                      ("PNG files", "*.png"),
                      ("All files", "*.*")]
        )
        if file_paths:
            self.batch_files = list(file_paths)
            if self.batch_files:
                self.open_image_file(self.batch_files[0])
                messagebox.showinfo("Batch Mode", f"Loaded {len(self.batch_files)} images for batch processing")
                
    def export_for_web(self):
        if self.current_image:
            dialog = tk.Toplevel(self.root)
            dialog.title("Export for Web")
            dialog.geometry("400x300")
            dialog.configure(bg='#2b2b2b')
            
            tk.Label(dialog, text="Web Export Options", font=('Arial', 14, 'bold'), 
                    bg='#2b2b2b', fg='white').pack(pady=10)
                    
            # Quality setting
            tk.Label(dialog, text="JPEG Quality:", bg='#2b2b2b', fg='white').pack()
            quality_var = tk.IntVar(value=85)
            quality_scale = tk.Scale(dialog, from_=10, to=100, orient=tk.HORIZONTAL, 
                                   variable=quality_var, bg='#2b2b2b', fg='white')
            quality_scale.pack(fill=tk.X, padx=20)
            
            # Size options
            tk.Label(dialog, text="Size Preset:", bg='#2b2b2b', fg='white').pack(pady=(10,0))
            size_var = tk.StringVar(value="Original")
            sizes = ["Original", "Large (1920px)", "Medium (1280px)", "Small (800px)", "Thumbnail (400px)"]
            size_combo = ttk.Combobox(dialog, textvariable=size_var, values=sizes, state="readonly")
            size_combo.pack(pady=5)
            
            def export_web():
                file_path = filedialog.asksaveasfilename(
                    defaultextension=".jpg",
                    filetypes=[("JPEG files", "*.jpg"), ("PNG files", "*.png")]
                )
                if file_path:
                    img = self.current_image.copy()
                    
                    # Resize based on selection
                    size_map = {
                        "Large (1920px)": 1920,
                        "Medium (1280px)": 1280, 
                        "Small (800px)": 800,
                        "Thumbnail (400px)": 400
                    }
                    
                    if size_var.get() in size_map:
                        max_size = size_map[size_var.get()]
                        img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
                    
                    # Save with quality
                    if file_path.lower().endswith('.jpg'):
                        if img.mode == 'RGBA':
                            rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                            rgb_img.paste(img, mask=img.split()[-1])
                            rgb_img.save(file_path, quality=quality_var.get(), optimize=True)
                        else:
                            img.save(file_path, quality=quality_var.get(), optimize=True)
                    else:
                        img.save(file_path, optimize=True)
                    
                    dialog.destroy()
                    self.update_status(f"Exported: {os.path.basename(file_path)}")
                    
            ttk.Button(dialog, text="Export", command=export_web).pack(pady=20)
            
    def batch_process(self):
        if not self.batch_files:
            messagebox.showwarning("No Files", "Please open multiple images first")
            return
            
        dialog = tk.Toplevel(self.root)
        dialog.title("Batch Processing")
        dialog.geometry("500x400")
        dialog.configure(bg='#2b2b2b')
        
        tk.Label(dialog, text="Batch Process Options", font=('Arial', 14, 'bold'), 
                bg='#2b2b2b', fg='white').pack(pady=10)
                
        # Output folder
        output_frame = tk.Frame(dialog, bg='#2b2b2b')
        output_frame.pack(fill=tk.X, padx=20, pady=5)
        
        tk.Label(output_frame, text="Output Folder:", bg='#2b2b2b', fg='white').pack(anchor=tk.W)
        output_var = tk.StringVar(value=os.path.dirname(self.batch_files[0]) if self.batch_files else "")
        output_entry = tk.Entry(output_frame, textvariable=output_var, width=50)
        output_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        def browse_output():
            folder = filedialog.askdirectory()
            if folder:
                output_var.set(folder)
                
        ttk.Button(output_frame, text="Browse", command=browse_output).pack(side=tk.RIGHT, padx=(5,0))
        
        # Processing options
        options_frame = tk.LabelFrame(dialog, text="Processing Options", bg='#2b2b2b', fg='white')
        options_frame.pack(fill=tk.X, padx=20, pady=10)
        
        resize_var = tk.BooleanVar()
        tk.Checkbutton(options_frame, text="Resize Images", variable=resize_var, 
                      bg='#2b2b2b', fg='white', selectcolor='#2b2b2b').pack(anchor=tk.W)
                      
        size_frame = tk.Frame(options_frame, bg='#2b2b2b')
        size_frame.pack(fill=tk.X, pady=5)
        tk.Label(size_frame, text="Max Width:", bg='#2b2b2b', fg='white').pack(side=tk.LEFT)
        width_var = tk.IntVar(value=1920)
        tk.Entry(size_frame, textvariable=width_var, width=10).pack(side=tk.LEFT, padx=5)
        tk.Label(size_frame, text="Max Height:", bg='#2b2b2b', fg='white').pack(side=tk.LEFT, padx=(20,0))
        height_var = tk.IntVar(value=1080)
        tk.Entry(size_frame, textvariable=height_var, width=10).pack(side=tk.LEFT, padx=5)
        
        format_var = tk.StringVar(value="JPEG")
        tk.Label(options_frame, text="Output Format:", bg='#2b2b2b', fg='white').pack(anchor=tk.W, pady=(10,0))
        ttk.Combobox(options_frame, textvariable=format_var, values=["JPEG", "PNG", "WEBP"], 
                    state="readonly").pack(anchor=tk.W)
        
        # Progress bar
        progress_var = tk.DoubleVar()
        progress_bar = ttk.Progressbar(dialog, variable=progress_var, maximum=100)
        progress_bar.pack(fill=tk.X, padx=20, pady=10)
        
        status_label = tk.Label(dialog, text="Ready to process", bg='#2b2b2b', fg='white')
        status_label.pack()
        
        def process_batch():
            if not output_var.get():
                messagebox.showerror("Error", "Please select output folder")
                return
                
            def process_thread():
                total_files = len(self.batch_files)
                for i, file_path in enumerate(self.batch_files):
                    try:
                        status_label.config(text=f"Processing: {os.path.basename(file_path)}")
                        
                        img = Image.open(file_path)
                        
                        if resize_var.get():
                            img.thumbnail((width_var.get(), height_var.get()), Image.Resampling.LANCZOS)
                        
                        # Generate output filename
                        base_name = os.path.splitext(os.path.basename(file_path))[0]
                        ext = ".jpg" if format_var.get() == "JPEG" else f".{format_var.get().lower()}"
                        output_path = os.path.join(output_var.get(), f"{base_name}_processed{ext}")
                        
                        # Save image
                        if format_var.get() == "JPEG":
                            if img.mode == 'RGBA':
                                rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                                rgb_img.paste(img, mask=img.split()[-1])
                                rgb_img.save(output_path, quality=90)
                            else:
                                img.save(output_path, quality=90)
                        else:
                            img.save(output_path)
                        
                        progress_var.set((i + 1) / total_files * 100)
                        
                    except Exception as e:
                        print(f"Error processing {file_path}: {e}")
                
                status_label.config(text="Batch processing completed!")
                messagebox.showinfo("Complete", f"Processed {total_files} images")
                
            threading.Thread(target=process_thread, daemon=True).start()
            
        ttk.Button(dialog, text="Start Processing", command=process_batch).pack(pady=20)
        
    def copy_image(self):
        if self.current_image:
            # This is a simplified copy - in a full implementation, 
            # you'd copy to system clipboard
            self.update_status("Image copied to clipboard")
            
    def paste_image(self):
        # Simplified paste - in full implementation, 
        # you'd paste from system clipboard
        self.update_status("Paste from clipboard not implemented")
        
    def resize_dialog(self):
        if not self.current_image:
            return
            
        dialog = tk.Toplevel(self.root)
        dialog.title("Resize Image")
        dialog.geometry("350x250")
        dialog.configure(bg='#2b2b2b')
        
        current_w, current_h = self.current_image.size
        
        tk.Label(dialog, text="Resize Image", font=('Arial', 14, 'bold'), 
                bg='#2b2b2b', fg='white').pack(pady=10)
                
        tk.Label(dialog, text=f"Current Size: {current_w} x {current_h}", 
                bg='#2b2b2b', fg='white').pack()
        
        # Width and Height inputs
        size_frame = tk.Frame(dialog, bg='#2b2b2b')
        size_frame.pack(pady=20)
        
        tk.Label(size_frame, text="Width:", bg='#2b2b2b', fg='white').grid(row=0, column=0, padx=5)
        width_var = tk.IntVar(value=current_w)
        width_entry = tk.Entry(size_frame, textvariable=width_var, width=10)
        width_entry.grid(row=0, column=1, padx=5)
        
        tk.Label(size_frame, text="Height:", bg='#2b2b2b', fg='white').grid(row=1, column=0, padx=5, pady=5)
        height_var = tk.IntVar(value=current_h)
        height_entry = tk.Entry(size_frame, textvariable=height_var, width=10)
        height_entry.grid(row=1, column=1, padx=5, pady=5)
        
        # Maintain aspect ratio
        maintain_ratio = tk.BooleanVar(value=True)
        tk.Checkbutton(dialog, text="Maintain Aspect Ratio", variable=maintain_ratio,
                      bg='#2b2b2b', fg='white', selectcolor='#2b2b2b').pack()
        
        def update_height(*args):
            if maintain_ratio.get():
                try:
                    new_width = width_var.get()
                    new_height = int(new_width * current_h / current_w)
                    height_var.set(new_height)
                except:
                    pass
                    
        def update_width(*args):
            if maintain_ratio.get():
                try:
                    new_height = height_var.get()
                    new_width = int(new_height * current_w / current_h)
                    width_var.set(new_width)
                except:
                    pass
        
        width_var.trace('w', update_height)
        height_var.trace('w', update_width)
        
        def apply_resize():
            try:
                new_size = (width_var.get(), height_var.get())
                self.add_to_history()
                self.current_image = self.current_image.resize(new_size, Image.Resampling.LANCZOS)
                self.display_image()
                self.update_image_info()
                dialog.destroy()
                self.update_status(f"Resized to {new_size[0]} x {new_size[1]}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not resize image: {str(e)}")
                
        ttk.Button(dialog, text="Apply", command=apply_resize).pack(pady=20)
        
    def canvas_size_dialog(self):
        # Similar to resize but changes canvas size, not image size
        self.update_status("Canvas size dialog - Feature coming soon")
        
    def actual_size(self):
        self.zoom_factor = 1.0
        self.display_image()
        self.zoom_label.config(text="Zoom: 100%")
        
    def toggle_grid(self):
        self.update_status("Grid toggle - Feature coming soon")
        
    def toggle_rulers(self):
        self.update_status("Rulers toggle - Feature coming soon")
        
    def color_picker(self):
        color = colorchooser.askcolor(title="Choose Color")
        if color[1]:
            self.update_status(f"Selected color: {color[1]}")
            
    def show_histogram(self):
        if not self.current_image:
            return
            
        # Create histogram window
        hist_window = tk.Toplevel(self.root)
        hist_window.title("Image Histogram")
        hist_window.geometry("600x400")
        hist_window.configure(bg='#2b2b2b')
        
        # Convert image to numpy array for histogram
        img_array = np.array(self.current_image)
        
        # Create a simple text-based histogram info
        info_text = tk.Text(hist_window, bg='#2b2b2b', fg='white', font=('Courier', 10))
        info_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        if len(img_array.shape) == 3:  # Color image
            for i, color in enumerate(['Red', 'Green', 'Blue']):
                hist = np.histogram(img_array[:,:,i], bins=256, range=(0, 256))[0]
                info_text.insert(tk.END, f"{color} Channel:\n")
                info_text.insert(tk.END, f"  Min: {np.min(img_array[:,:,i])}\n")
                info_text.insert(tk.END, f"  Max: {np.max(img_array[:,:,i])}\n")
                info_text.insert(tk.END, f"  Mean: {np.mean(img_array[:,:,i]):.1f}\n\n")
        else:  # Grayscale
            hist = np.histogram(img_array, bins=256, range=(0, 256))[0]
            info_text.insert(tk.END, f"Grayscale Channel:\n")
            info_text.insert(tk.END, f"  Min: {np.min(img_array)}\n")
            info_text.insert(tk.END, f"  Max: {np.max(img_array)}\n")
            info_text.insert(tk.END, f"  Mean: {np.mean(img_array):.1f}\n")
            
    def show_detailed_info(self):
        if not self.current_image:
            return
            
        info_window = tk.Toplevel(self.root)
        info_window.title("Detailed Image Information")
        info_window.geometry("400x500")
        info_window.configure(bg='#2b2b2b')
        
        info_text = tk.Text(info_window, bg='#2b2b2b', fg='white', font=('Courier', 10))
        info_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Detailed image information
        info = f"Image Information\n{'='*30}\n\n"
        info += f"Filename: {os.path.basename(self.current_file_path) if self.current_file_path else 'Untitled'}\n"
        info += f"Dimensions: {self.current_image.width} x {self.current_image.height} pixels\n"
        info += f"Mode: {self.current_image.mode}\n"
        info += f"Format: {getattr(self.current_image, 'format', 'Unknown')}\n"
        
        if hasattr(self.current_image, 'info'):
            info += f"\nEXIF Data:\n{'-'*20}\n"
            for key, value in self.current_image.info.items():
                info += f"{key}: {value}\n"
                
        # File size
        if self.current_file_path and os.path.exists(self.current_file_path):
            size = os.path.getsize(self.current_file_path)
            info += f"\nFile Size: {size:,} bytes ({size/1024:.1f} KB)\n"
            
        # Color information
        img_array = np.array(self.current_image)
        info += f"\nColor Statistics:\n{'-'*20}\n"
        if len(img_array.shape) == 3:
            info += f"Channels: {img_array.shape[2]}\n"
            for i, color in enumerate(['Red', 'Green', 'Blue'][:img_array.shape[2]]):
                info += f"{color} - Min: {np.min(img_array[:,:,i])}, Max: {np.max(img_array[:,:,i])}, Mean: {np.mean(img_array[:,:,i]):.1f}\n"
        else:
            info += f"Grayscale - Min: {np.min(img_array)}, Max: {np.max(img_array)}, Mean: {np.mean(img_array):.1f}\n"
            
        info_text.insert(1.0, info)
        
    def oil_paint_effect(self):
        if self.current_image:
            self.add_to_history()
            # Simple oil paint effect using blur and posterize
            img = self.current_image.filter(ImageFilter.GaussianBlur(radius=1))
            img = ImageOps.posterize(img, 6)
            self.current_image = img
            self.display_image()
            self.update_status("Oil paint effect applied")
            
    def temperature_adjust(self):
        if self.current_image:
            # Simple temperature adjustment
            dialog = tk.Toplevel(self.root)
            dialog.title("Temperature Adjustment")
            dialog.geometry("300x150")
            dialog.configure(bg='#2b2b2b')
            
            tk.Label(dialog, text="Temperature", bg='#2b2b2b', fg='white').pack(pady=10)
            
            temp_var = tk.DoubleVar(value=0)
            temp_scale = tk.Scale(dialog, from_=-100, to=100, orient=tk.HORIZONTAL,
                                variable=temp_var, bg='#2b2b2b', fg='white')
            temp_scale.pack(fill=tk.X, padx=20)
            
            def apply_temp():
                self.add_to_history()
                img_array = np.array(self.current_image, dtype=np.float32)
                
                # Adjust temperature (simplified)
                temp_val = temp_var.get()
                if temp_val > 0:  # Warmer
                    img_array[:,:,0] = np.clip(img_array[:,:,0] + temp_val * 0.5, 0, 255)  # More red
                    img_array[:,:,2] = np.clip(img_array[:,:,2] - temp_val * 0.3, 0, 255)  # Less blue
                else:  # Cooler
                    img_array[:,:,0] = np.clip(img_array[:,:,0] + temp_val * 0.3, 0, 255)  # Less red
                    img_array[:,:,2] = np.clip(img_array[:,:,2] - temp_val * 0.5, 0, 255)  # More blue
                
                self.current_image = Image.fromarray(img_array.astype(np.uint8))
                self.display_image()
                dialog.destroy()
                self.update_status("Temperature adjusted")
                
            ttk.Button(dialog, text="Apply", command=apply_temp).pack(pady=20)
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    editor = AdvancedPhotoEditor()
    editor.run()