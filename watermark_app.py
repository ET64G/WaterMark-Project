# TODO: Imports - Core libraries for GUI (tkinter), image processing (Pillow), and file operations
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw, ImageFont
import os
import math


class WatermarkApplication:
    """
    TODO: Main Application Class - Desktop watermarking application with Tkinter GUI
    Handles image upload, watermark application (text/logo), preview, and save functionality
    """
    def __init__(self, root):
        # TODO: Initialization - Sets up window properties, application variables, and initializes UI
        self.root = root
        self.root.title("Watermark Application")
        self.root.geometry("1200x750")
        self.root.configure(bg="#f5f5f5")
        self.root.minsize(1000, 600)
        
        # TODO: Application State Variables - Stores original image, watermark settings, and processed images
        self.original_image = None
        self.watermark_logo = None
        self.watermark_text = tk.StringVar(value="")
        self.position = tk.StringVar(value="bottom-right")
        self.opacity = tk.IntVar(value=50)
        self.size = tk.StringVar(value="medium")
        self.watermarked_image = None
        
        # TODO: UI Setup - Creates all GUI widgets and initializes with default mountain background
        self.create_widgets()
        
        # TODO: Auto-initialize - Loads mountain range background image on startup
        self.root.after(100, self.reset_to_mountain_background)
        
    def create_widgets(self):
        # TODO: UI Creation Method - Builds the complete user interface layout
        # TODO: Header Section - Application title bar with gradient background
        header_frame = tk.Frame(self.root, bg="#667eea", height=60)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        header_label = tk.Label(
            header_frame,
            text="🖼️ Watermark Application",
            font=("Segoe UI", 20, "bold"),
            bg="#667eea",
            fg="white"
        )
        header_label.pack(expand=True)
        
        # TODO: Main Layout Container - Contains preview area and control sidebar
        main_frame = tk.Frame(self.root, bg="#f5f5f5")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # TODO: Image Preview Area - Left side canvas for displaying images (original and watermarked)
        preview_frame = tk.Frame(main_frame, bg="#f9f9f9", relief=tk.RAISED, bd=2)
        preview_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        preview_label = tk.Label(
            preview_frame,
            text="Image Preview",
            font=("Segoe UI", 12, "bold"),
            bg="#f9f9f9",
            fg="#333"
        )
        preview_label.pack(pady=10)
        
        self.preview_canvas = tk.Canvas(
            preview_frame,
            bg="white",
            highlightthickness=1,
            highlightbackground="#ccc"
        )
        self.preview_canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Placeholder text
        self.preview_placeholder = tk.Label(
            self.preview_canvas,
            text="Upload an image to get started",
            font=("Segoe UI", 14),
            bg="white",
            fg="#999"
        )
        self.preview_canvas.create_window(
            self.preview_canvas.winfo_reqwidth() // 2,
            self.preview_canvas.winfo_reqheight() // 2,
            window=self.preview_placeholder
        )
        
        # TODO: Controls Sidebar - Right side panel with scrollable canvas for all controls
        sidebar_container = tk.Frame(main_frame, width=350, bg="#f5f5f5")
        sidebar_container.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(10, 0))
        sidebar_container.pack_propagate(False)
        
        # TODO: Scrollable Sidebar Implementation - Enables vertical scrolling for all control sections
        sidebar_canvas = tk.Canvas(sidebar_container, bg="#f5f5f5", highlightthickness=0)
        sidebar_scrollbar = ttk.Scrollbar(sidebar_container, orient="vertical", command=sidebar_canvas.yview)
        sidebar_frame = tk.Frame(sidebar_canvas, bg="#f5f5f5")
        
        def update_scroll_region(event=None):
            sidebar_canvas.update_idletasks()
            sidebar_canvas.configure(scrollregion=sidebar_canvas.bbox("all"))
        
        def configure_canvas_window(event):
            # Make the canvas window match the canvas width
            canvas_width = event.width
            sidebar_canvas.itemconfig(sidebar_canvas_window, width=canvas_width)
        
        sidebar_frame.bind("<Configure>", update_scroll_region)
        sidebar_canvas.bind("<Configure>", configure_canvas_window)
        
        sidebar_canvas_window = sidebar_canvas.create_window((0, 0), window=sidebar_frame, anchor="nw")
        sidebar_canvas.configure(yscrollcommand=sidebar_scrollbar.set)
        
        sidebar_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sidebar_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind mousewheel to canvas for scrolling
        def _on_mousewheel(event):
            sidebar_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        sidebar_canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Store references for later updates
        self.sidebar_canvas = sidebar_canvas
        self.sidebar_frame = sidebar_frame
        
        # TODO: Image Upload Control Section - Buttons for selecting images and resetting to default background
        upload_section = self.create_section(sidebar_frame, "📤 Image Upload")
        upload_btn = tk.Button(
            upload_section,
            text="Select Image",
            command=self.upload_image,
            bg="#667eea",
            fg="white",
            font=("Segoe UI", 10),
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor="hand2"
        )
        upload_btn.pack(fill=tk.X, pady=5)
        
        reset_btn = tk.Button(
            upload_section,
            text="Reset to Mountain Background",
            command=self.reset_to_mountain_background,
            bg="#17a2b8",
            fg="white",
            font=("Segoe UI", 10),
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor="hand2"
        )
        reset_btn.pack(fill=tk.X, pady=5)
        
        self.upload_status = tk.Label(
            upload_section,
            text="Ready to upload",
            font=("Segoe UI", 9),
            fg="#666",
            bg="#f9f9f9"
        )
        self.upload_status.pack(pady=5)
        
        # TODO: Watermark Type Selection - Text input or logo upload for watermark source
        watermark_section = self.create_section(sidebar_frame, "💧 Watermark Type")
        
        text_entry = tk.Entry(
            watermark_section,
            textvariable=self.watermark_text,
            font=("Segoe UI", 10),
            relief=tk.SOLID,
            bd=1
        )
        text_entry.pack(fill=tk.X, pady=5)
        text_entry.insert(0, "Enter watermark text")
        text_entry.bind("<FocusIn>", lambda e: text_entry.delete(0, tk.END) if text_entry.get() == "Enter watermark text" else None)
        
        or_label = tk.Label(
            watermark_section,
            text="OR",
            font=("Segoe UI", 9),
            fg="#999",
            bg="#f9f9f9"
        )
        or_label.pack(pady=5)
        
        logo_btn = tk.Button(
            watermark_section,
            text="Select Logo Image",
            command=self.upload_logo,
            bg="#6c757d",
            fg="white",
            font=("Segoe UI", 10),
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor="hand2"
        )
        logo_btn.pack(fill=tk.X, pady=5)
        
        # TODO: Position Selection - Radio buttons for choosing watermark placement (5 positions)
        position_section = self.create_section(sidebar_frame, "📍 Position")
        
        positions = [
            ("Top Left", "top-left"),
            ("Top Right", "top-right"),
            ("Center", "center"),
            ("Bottom Left", "bottom-left"),
            ("Bottom Right", "bottom-right")
        ]
        
        for text, value in positions:
            radio = tk.Radiobutton(
                position_section,
                text=text,
                variable=self.position,
                value=value,
                font=("Segoe UI", 10),
                bg="#f9f9f9",
                fg="#555",
                activebackground="#f9f9f9",
                selectcolor="white",
                cursor="hand2"
            )
            radio.pack(anchor=tk.W, pady=2)
        
        # TODO: Settings Panel - Controls for opacity (0-100%) and size (small/medium/large)
        settings_section = self.create_section(sidebar_frame, "⚙️ Settings")
        
        # TODO: Opacity Control - Slider to adjust watermark transparency
        opacity_frame = tk.Frame(settings_section, bg="#f9f9f9")
        opacity_frame.pack(fill=tk.X, pady=5)
        
        opacity_label = tk.Label(
            opacity_frame,
            text="Opacity:",
            font=("Segoe UI", 10),
            bg="#f9f9f9",
            fg="#666"
        )
        opacity_label.pack(side=tk.LEFT)
        
        self.opacity_value_label = tk.Label(
            opacity_frame,
            text="50%",
            font=("Segoe UI", 10),
            bg="#f9f9f9",
            fg="#333"
        )
        self.opacity_value_label.pack(side=tk.RIGHT)
        
        opacity_scale = tk.Scale(
            settings_section,
            from_=0,
            to=100,
            orient=tk.HORIZONTAL,
            variable=self.opacity,
            command=self.update_opacity_label,
            bg="#f9f9f9",
            fg="#333",
            highlightthickness=0,
            cursor="hand2"
        )
        opacity_scale.pack(fill=tk.X, pady=5)
        
        # TODO: Size Control - Dropdown combobox for watermark size selection
        size_frame = tk.Frame(settings_section, bg="#f9f9f9")
        size_frame.pack(fill=tk.X, pady=5)
        
        size_label = tk.Label(
            size_frame,
            text="Size:",
            font=("Segoe UI", 10),
            bg="#f9f9f9",
            fg="#666"
        )
        size_label.pack(side=tk.LEFT)
        
        size_options = ["small", "medium", "large"]
        size_combo = ttk.Combobox(
            size_frame,
            textvariable=self.size,
            values=size_options,
            state="readonly",
            font=("Segoe UI", 10),
            width=10
        )
        size_combo.pack(side=tk.RIGHT)
        size_combo.current(1)
        
        # TODO: Action Buttons Section - Preview and Save buttons for watermark operations
        actions_section = self.create_section(sidebar_frame, "🎬 Actions")
        
        preview_btn = tk.Button(
            actions_section,
            text="Preview Watermark",
            command=self.preview_watermark,
            bg="#667eea",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            padx=20,
            pady=10,
            cursor="hand2"
        )
        preview_btn.pack(fill=tk.X, pady=5)
        
        save_btn = tk.Button(
            actions_section,
            text="Save Watermarked Image",
            command=self.save_watermark,
            bg="#28a745",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            padx=20,
            pady=10,
            cursor="hand2"
        )
        save_btn.pack(fill=tk.X, pady=5)
        
        # TODO: Status Bar - Bottom panel showing application status messages and feedback
        self.status_bar = tk.Label(
            self.root,
            text="Application ready. Select an image to begin watermarking.",
            font=("Segoe UI", 9),
            bg="#f0f0f0",
            fg="#666",
            anchor=tk.W,
            padx=20,
            pady=8
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Update scroll region after all widgets are created
        self.root.after(100, lambda: self.sidebar_canvas.configure(scrollregion=self.sidebar_canvas.bbox("all")))
        
    def create_section(self, parent, title):
        # TODO: UI Helper Method - Creates a styled section container with title for grouping controls
        section = tk.Frame(parent, bg="#f9f9f9", relief=tk.RAISED, bd=1)
        section.pack(fill=tk.X, pady=5, padx=5)
        
        title_label = tk.Label(
            section,
            text=title,
            font=("Segoe UI", 10, "bold"),
            bg="#f9f9f9",
            fg="#333"
        )
        title_label.pack(anchor=tk.W, padx=15, pady=(10, 5))
        
        content_frame = tk.Frame(section, bg="#f9f9f9")
        content_frame.pack(fill=tk.BOTH, padx=15, pady=(0, 10))
        
        return content_frame
    
    def update_opacity_label(self, value=None):
        # TODO: Opacity Display Update - Updates the opacity percentage label when slider changes
        self.opacity_value_label.config(text=f"{self.opacity.get()}%")
    
    def upload_image(self):
        # TODO: Image Upload Handler - Opens file dialog to select and load an image file
        file_path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.gif *.bmp"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            try:
                self.original_image = Image.open(file_path)
                self.original_image_path = file_path
                self.display_image(self.original_image)
                self.upload_status.config(text=f"Loaded: {os.path.basename(file_path)}")
                self.update_status(f"Image loaded successfully: {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load image: {str(e)}")
                self.update_status("Failed to load image")
    
    def upload_logo(self):
        # TODO: Logo Upload Handler - Opens file dialog to select watermark logo/image file
        file_path = filedialog.askopenfilename(
            title="Select Logo Image",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.gif *.bmp"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            try:
                self.watermark_logo = Image.open(file_path)
                self.update_status(f"Logo loaded: {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load logo: {str(e)}")
                self.update_status("Failed to load logo")
    
    def create_mountain_background(self, width=1200, height=800):
        # TODO: Mountain Background Generator - Creates programmatic mountain range image with sky gradient
        # TODO: Visual Elements - Includes layered mountains, snow caps, clouds, and sun for default background
        img = Image.new('RGB', (width, height), (135, 206, 235))  # Sky blue
        draw = ImageDraw.Draw(img)
        
        # Create sky gradient
        for y in range(height):
            # Gradient from light blue at top to darker blue
            ratio = y / height
            r = int(135 + (70 - 135) * ratio)
            g = int(206 + (130 - 206) * ratio)
            b = int(235 + (180 - 235) * ratio)
            draw.line([(0, y), (width, y)], fill=(r, g, b))
        
        # Draw sun/moon (optional)
        sun_y = int(height * 0.2)
        sun_x = int(width * 0.75)
        sun_radius = 60
        draw.ellipse([sun_x - sun_radius, sun_y - sun_radius,
                     sun_x + sun_radius, sun_y + sun_radius],
                    fill=(255, 255, 200))
        
        # Draw distant mountains (back layer) - lighter gray/blue
        mountain_points_back = [
            (0, int(height * 0.6)),
            (int(width * 0.15), int(height * 0.4)),
            (int(width * 0.3), int(height * 0.5)),
            (int(width * 0.45), int(height * 0.35)),
            (int(width * 0.6), int(height * 0.45)),
            (int(width * 0.75), int(height * 0.38)),
            (int(width * 0.9), int(height * 0.48)),
            (width, int(height * 0.42)),
            (width, height),
            (0, height)
        ]
        draw.polygon(mountain_points_back, fill=(100, 130, 150))
        
        # Draw middle mountains - medium gray
        mountain_points_mid = [
            (0, int(height * 0.75)),
            (int(width * 0.2), int(height * 0.55)),
            (int(width * 0.35), int(height * 0.65)),
            (int(width * 0.5), int(height * 0.48)),
            (int(width * 0.65), int(height * 0.58)),
            (int(width * 0.8), int(height * 0.52)),
            (width, int(height * 0.62)),
            (width, height),
            (0, height)
        ]
        draw.polygon(mountain_points_mid, fill=(70, 90, 100))
        
        # Draw foreground mountains - darker gray
        mountain_points_front = [
            (0, int(height * 0.85)),
            (int(width * 0.25), int(height * 0.65)),
            (int(width * 0.4), int(height * 0.72)),
            (int(width * 0.55), int(height * 0.58)),
            (int(width * 0.7), int(height * 0.68)),
            (int(width * 0.85), int(height * 0.62)),
            (width, int(height * 0.7)),
            (width, height),
            (0, height)
        ]
        draw.polygon(mountain_points_front, fill=(50, 65, 75))
        
        # Add some snow caps on peaks
        snow_points = [
            (int(width * 0.35), int(height * 0.65)),
            (int(width * 0.38), int(height * 0.6)),
            (int(width * 0.4), int(height * 0.65)),
        ]
        draw.polygon(snow_points, fill=(240, 248, 255))
        
        snow_points2 = [
            (int(width * 0.55), int(height * 0.58)),
            (int(width * 0.58), int(height * 0.53)),
            (int(width * 0.6), int(height * 0.58)),
        ]
        draw.polygon(snow_points2, fill=(240, 248, 255))
        
        snow_points3 = [
            (int(width * 0.25), int(height * 0.65)),
            (int(width * 0.28), int(height * 0.6)),
            (int(width * 0.3), int(height * 0.65)),
        ]
        draw.polygon(snow_points3, fill=(240, 248, 255))
        
        # Add some clouds
        cloud_y = int(height * 0.15)
        for cloud_x in [int(width * 0.1), int(width * 0.4), int(width * 0.7)]:
            for offset in [(0, 0), (30, -5), (60, 0), (30, 5)]:
                draw.ellipse([cloud_x + offset[0] - 20, cloud_y + offset[1] - 10,
                             cloud_x + offset[0] + 20, cloud_y + offset[1] + 10],
                            fill=(250, 250, 250))
        
        return img
    
    def reset_to_mountain_background(self):
        # TODO: Reset Function - Replaces current image with default mountain range background
        try:
            # Create mountain background (standard size)
            self.original_image = self.create_mountain_background(1200, 800)
            self.original_image_path = None  # No file path for generated image
            self.display_image(self.original_image)
            self.upload_status.config(text="Mountain background loaded")
            self.update_status("Mountain range background displayed")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create mountain background: {str(e)}")
            self.update_status("Failed to create mountain background")
    
    def display_image(self, image):
        # TODO: Image Display Method - Resizes and displays image in preview canvas with aspect ratio preservation
        self.preview_canvas.update()
        canvas_width = self.preview_canvas.winfo_width()
        canvas_height = self.preview_canvas.winfo_height()
        
        # Resize image to fit canvas while maintaining aspect ratio
        img_width, img_height = image.size
        scale = min(
            (canvas_width - 20) / img_width,
            (canvas_height - 20) / img_height
        )
        
        new_width = int(img_width * scale)
        new_height = int(img_height * scale)
        
        display_image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        self.photo = ImageTk.PhotoImage(display_image)
        
        # Clear canvas and display image
        self.preview_canvas.delete("all")
        self.preview_canvas.create_image(
            canvas_width // 2,
            canvas_height // 2,
            image=self.photo,
            anchor=tk.CENTER
        )
        
        # Store the display image for reference
        self.display_image_obj = display_image
    
    def preview_watermark(self):
        # TODO: Watermark Preview Handler - Applies watermark to image and displays result in preview area
        # TODO: Validation - Checks for image and watermark type before processing
        if not self.original_image:
            messagebox.showwarning("Warning", "Please upload an image first!")
            return
        
        # Check if watermark type is selected
        has_text = self.watermark_text.get() and self.watermark_text.get() != "Enter watermark text"
        
        if not self.watermark_logo and not has_text:
            messagebox.showwarning("Warning", "Please enter watermark text or select a logo image!")
            return
        
        try:
            # Create a copy of the original image
            watermarked = self.original_image.copy().convert("RGBA")
            
            if self.watermark_logo:
                # Apply logo watermark
                watermarked = self.apply_logo_watermark(watermarked, self.watermark_logo)
            elif has_text:
                # Apply text watermark
                watermarked = self.apply_text_watermark(watermarked, self.watermark_text.get())
            
            # Convert back to RGB for display
            if watermarked.mode == "RGBA":
                background = Image.new("RGB", watermarked.size, (255, 255, 255))
                background.paste(watermarked, mask=watermarked.split()[3])
                watermarked = background
            
            self.watermarked_image = watermarked
            self.display_image(watermarked)
            self.update_status("Watermark preview updated successfully")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to apply watermark: {str(e)}")
            self.update_status("Failed to apply watermark")
    
    def apply_logo_watermark(self, base_image, logo_image):
        # TODO: Logo Watermark Application - Overlays logo image onto base image with position, size, and opacity settings
        # TODO: Processing Steps - Resize logo, apply opacity, calculate position, composite onto base image
        base_width, base_height = base_image.size
        size_ratio = {"small": 0.1, "medium": 0.2, "large": 0.3}
        ratio = size_ratio.get(self.size.get(), 0.2)
        
        logo_width = int(base_width * ratio)
        logo_height = int(logo_width * (logo_image.height / logo_image.width))
        
        # Resize logo
        logo_resized = logo_image.resize((logo_width, logo_height), Image.Resampling.LANCZOS)
        
        # Convert logo to RGBA if not already
        if logo_resized.mode != "RGBA":
            logo_resized = logo_resized.convert("RGBA")
        
        # Apply opacity
        opacity = self.opacity.get() / 100.0
        alpha = logo_resized.split()[3]
        alpha = alpha.point(lambda p: int(p * opacity))
        logo_resized.putalpha(alpha)
        
        # Calculate position
        x, y = self.calculate_position(base_width, base_height, logo_width, logo_height)
        
        # Create transparent overlay
        overlay = Image.new("RGBA", base_image.size, (0, 0, 0, 0))
        overlay.paste(logo_resized, (x, y), logo_resized)
        
        # Composite the overlay onto the base image
        watermarked = Image.alpha_composite(base_image, overlay)
        
        return watermarked
    
    def apply_text_watermark(self, base_image, text):
        # TODO: Text Watermark Application - Renders text watermark onto image with font, position, and opacity
        # TODO: Text Rendering - Calculates font size, position, applies opacity, and draws with outline for visibility
        # Create a drawing context
        draw = ImageDraw.Draw(base_image)
        
        base_width, base_height = base_image.size
        size_ratio = {"small": 0.05, "medium": 0.08, "large": 0.12}
        font_size = int(base_width * size_ratio.get(self.size.get(), 0.08))
        
        # Try to use a nice font, fallback to default
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except:
            try:
                font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", font_size)
            except:
                font = ImageFont.load_default()
        
        # Get text bounding box
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Calculate position
        x, y = self.calculate_position(base_width, base_height, text_width, text_height)
        
        # Apply opacity
        opacity = self.opacity.get()
        fill_color = (255, 255, 255, int(255 * opacity / 100))
        outline_color = (0, 0, 0, int(255 * opacity / 100))
        
        # Draw text with outline for better visibility
        for adj in range(-2, 3):
            for adj2 in range(-2, 3):
                draw.text((x + adj, y + adj2), text, font=font, fill=outline_color)
        draw.text((x, y), text, font=font, fill=fill_color)
        
        return base_image
    
    def calculate_position(self, img_width, img_height, watermark_width, watermark_height):
        # TODO: Position Calculator - Computes x,y coordinates for watermark based on selected position option
        # TODO: Position Options - Supports 5 positions: top-left, top-right, center, bottom-left, bottom-right
        position = self.position.get()
        padding = 10
        
        if position == "top-left":
            return (padding, padding)
        elif position == "top-right":
            return (img_width - watermark_width - padding, padding)
        elif position == "center":
            return ((img_width - watermark_width) // 2, (img_height - watermark_height) // 2)
        elif position == "bottom-left":
            return (padding, img_height - watermark_height - padding)
        elif position == "bottom-right":
            return (img_width - watermark_width - padding, img_height - watermark_height - padding)
        else:
            return (padding, padding)
    
    def save_watermark(self):
        # TODO: Save Handler - Opens save dialog and exports watermarked image in PNG or JPEG format
        # TODO: Format Handling - Converts RGBA to RGB for JPEG, preserves transparency for PNG
        if not self.watermarked_image:
            messagebox.showwarning("Warning", "Please preview the watermark first!")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Save Watermarked Image",
            defaultextension=".png",
            filetypes=[
                ("PNG files", "*.png"),
                ("JPEG files", "*.jpg"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            try:
                # Determine format from extension
                if file_path.lower().endswith('.jpg') or file_path.lower().endswith('.jpeg'):
                    save_image = self.watermarked_image.convert("RGB")
                    save_image.save(file_path, "JPEG", quality=95)
                else:
                    self.watermarked_image.save(file_path, "PNG")
                
                self.update_status(f"Image saved successfully: {os.path.basename(file_path)}")
                messagebox.showinfo("Success", "Watermarked image saved successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save image: {str(e)}")
                self.update_status("Failed to save image")
    
    def update_status(self, message):
        # TODO: Status Update Method - Updates the status bar with operation feedback messages
        self.status_bar.config(text=f"● {message}")


def main():
    # TODO: Application Entry Point - Creates root window, initializes application, and starts event loop
    root = tk.Tk()
    app = WatermarkApplication(root)
    root.mainloop()


if __name__ == "__main__":
    # TODO: Main Execution - Runs application when script is executed directly
    main()

