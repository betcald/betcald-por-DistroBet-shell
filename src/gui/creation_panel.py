"""
Creation Panel Widget
Center panel for creating new containers
"""

import tkinter as tk
import ttkbootstrap as ttk
from typing import List, Callable, Optional


class CreationPanel(ttk.Frame):
    """Widget for creating new containers"""
    
    def __init__(self, parent, on_create_callback: Optional[Callable] = None):
        """
        Initialize creation panel
        
        Args:
            parent: Parent widget
            on_create_callback: Callback function when create is clicked
        """
        super().__init__(parent)
        
        self.on_create_callback = on_create_callback
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the UI components"""
        # Title label
        title = ttk.Label(
            self,
            text="Create New Container",
            font=("Helvetica", 12, "bold")
        )
        title.pack(pady=(0, 20), anchor="w")
        
        # Form frame
        form_frame = ttk.Frame(self)
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20)
        
        # Image selection
        image_label = ttk.Label(form_frame, text="Container Image:", font=("Helvetica", 10))
        image_label.pack(anchor="w", pady=(10, 5))
        
        self.image_combo = ttk.Combobox(
            form_frame,
            state="readonly",
            width=40,
            font=("Helvetica", 10)
        )
        self.image_combo.pack(fill=tk.X, pady=(0, 20))
        self.image_combo.set("Loading images...")
        
        # Container name
        name_label = ttk.Label(form_frame, text="Container Name:", font=("Helvetica", 10))
        name_label.pack(anchor="w", pady=(10, 5))
        
        self.name_entry = ttk.Entry(form_frame, width=40, font=("Helvetica", 10))
        self.name_entry.pack(fill=tk.X, pady=(0, 20))
        
        # Create button
        button_frame = ttk.Frame(form_frame)
        button_frame.pack(pady=20)
        
        self.create_button = ttk.Button(
            button_frame,
            text="Create Container",
            command=self._on_create_clicked,
            bootstyle="success",
            width=20
        )
        self.create_button.pack()
        
        # Loading indicator (hidden by default)
        self.loading_label = ttk.Label(
            form_frame,
            text="Creating container...",
            font=("Helvetica", 10, "italic"),
            foreground="#FFAA00"
        )
        # Don't pack it yet, will show when loading
        
        # Info text
        info_text = (
            "Select a container image from the dropdown\n"
            "and provide a unique name for your container.\n\n"
            "Popular images:\n"
            "• quay.io/fedora/fedora:41\n"
            "• docker.io/library/ubuntu:24.04\n"
            "• docker.io/library/archlinux:latest\n"
            "• docker.io/library/debian:stable"
        )
        
        info_label = ttk.Label(
            form_frame,
            text=info_text,
            font=("Helvetica", 9),
            foreground="#888888",
            justify=tk.LEFT
        )
        info_label.pack(pady=(20, 0), anchor="w")
    
    def _on_create_clicked(self):
        """Handle create button click"""
        if self.on_create_callback:
            image = self.get_selected_image()
            name = self.get_container_name()
            
            # Validate
            if not image or image == "Loading images...":
                return
            
            if not name or not name.strip():
                return
            
            self.on_create_callback(name.strip(), image)
    
    def populate_images(self, images: List[str]):
        """
        Populate the image dropdown
        
        Args:
            images: List of image names
        """
        self.image_combo['values'] = images
        if images:
            self.image_combo.set(images[0])
        else:
            self.image_combo.set("No images available")
    
    def get_selected_image(self) -> str:
        """
        Get the selected image
        
        Returns:
            Image name
        """
        return self.image_combo.get()
    
    def get_container_name(self) -> str:
        """
        Get the container name from entry
        
        Returns:
            Container name
        """
        return self.name_entry.get()
    
    def clear_form(self):
        """Clear the form fields"""
        self.name_entry.delete(0, tk.END)
        if self.image_combo['values']:
            self.image_combo.current(0)
    
    def set_loading(self, is_loading: bool):
        """
        Set loading state
        
        Args:
            is_loading: True to show loading, False to hide
        """
        if is_loading:
            self.create_button.config(state=tk.DISABLED)
            self.loading_label.pack(pady=10)
        else:
            self.create_button.config(state=tk.NORMAL)
            self.loading_label.pack_forget()
