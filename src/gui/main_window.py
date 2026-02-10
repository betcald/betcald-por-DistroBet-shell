"""
Main Window
Primary application window that orchestrates all components
"""

import tkinter as tk
import ttkbootstrap as ttk
from tkinter import messagebox
from typing import Optional

from ..core.distrobox_manager import DistroboxManager
from ..core.container import Container
from ..utils.threading_helper import AsyncTask
from ..utils.logger import get_logger

from .container_list import ContainerList
from .creation_panel import CreationPanel
from .log_viewer import LogViewer
from .control_buttons import ControlButtons


class MainWindow:
    """Main application window"""
    
    WINDOW_TITLE = "DistroBet-shell"
    WINDOW_SIZE = "1200x700"
    REFRESH_INTERVAL = 3000  # milliseconds
    
    def __init__(self):
        """Initialize the main window"""
        self.logger = get_logger()
        self.distrobox_manager = DistroboxManager()
        self.selected_container: Optional[Container] = None
        
        # Create main window
        self.root = ttk.Window(themename="darkly")
        self.root.title(self.WINDOW_TITLE)
        self.root.geometry(self.WINDOW_SIZE)
        
        # Setup UI
        self._setup_ui()
        
        # Initialize data
        self._initialize_data()
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self._on_exit)
    
    def _setup_ui(self):
        """Setup the user interface"""
        # Main container
        main_container = ttk.Frame(self.root, padding=10)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Top section with three panels
        top_frame = ttk.Frame(main_container)
        top_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Create three-column layout using grid
        top_frame.columnconfigure(0, weight=1, minsize=200)
        top_frame.columnconfigure(1, weight=2, minsize=400)
        top_frame.columnconfigure(2, weight=1, minsize=300)
        top_frame.rowconfigure(0, weight=1)
        
        # Left panel - Container list
        self.container_list = ContainerList(
            top_frame,
            on_select_callback=self._on_container_selected
        )
        self.container_list.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        
        # Center panel - Creation form
        self.creation_panel = CreationPanel(
            top_frame,
            on_create_callback=self._on_create_container
        )
        self.creation_panel.grid(row=0, column=1, sticky="nsew", padx=5)
        
        # Right panel - Log viewer
        self.log_viewer = LogViewer(top_frame)
        self.log_viewer.grid(row=0, column=2, sticky="nsew", padx=(5, 0))
        
        # Bottom section - Control buttons
        self.control_buttons = ControlButtons(
            main_container,
            callbacks={
                'start': self._on_start_container,
                'stop': self._on_stop_container,
                'delete': self._on_delete_container,
                'terminal': self._on_open_terminal,
                'refresh': self._on_manual_refresh,
                'exit': self._on_exit
            }
        )
        self.control_buttons.pack(fill=tk.X, pady=(10, 0))
    
    def _initialize_data(self):
        """Initialize data by loading containers and images"""
        self.log_viewer.log("Initializing application...", "info")
        
        # Load available images in background
        def load_images():
            return self.distrobox_manager.get_available_images()
        
        def on_images_loaded(images):
            self.creation_panel.populate_images(images)
            self.log_viewer.log(f"Loaded {len(images)} available images", "success")
        
        def on_images_error(error):
            self.log_viewer.log(f"Error loading images: {error}", "error")
            self.creation_panel.populate_images([])
        
        task = AsyncTask(
            target_function=load_images,
            callback=lambda result: self.root.after(0, on_images_loaded, result),
            error_callback=lambda error: self.root.after(0, on_images_error, error)
        )
        task.start()
        
        # Load containers
        self._refresh_containers()
    
    def _refresh_containers(self):
        """Refresh the container list"""
        def load_containers():
            return self.distrobox_manager.list_containers()
        
        def on_containers_loaded(containers):
            self.container_list.refresh(containers)
            self.logger.info(f"Refreshed container list: {len(containers)} containers")
        
        def on_containers_error(error):
            self.log_viewer.log(f"Error loading containers: {error}", "error")
            self.logger.error(f"Error loading containers: {error}")
        
        task = AsyncTask(
            target_function=load_containers,
            callback=lambda result: self.root.after(0, on_containers_loaded, result),
            error_callback=lambda error: self.root.after(0, on_containers_error, error)
        )
        task.start()
    
    def _on_manual_refresh(self):
        """Handle manual refresh button click"""
        self.log_viewer.log("Refreshing container list...", "info")
        self._refresh_containers()
    
    def _on_container_selected(self, container: Optional[Container]):
        """Handle container selection"""
        self.selected_container = container
        self.control_buttons.update_button_states(container)
        
        if container:
            self.log_viewer.log(f"Selected container: {container.name}", "info")
    
    def _on_create_container(self, name: str, image: str):
        """Handle container creation"""
        self.log_viewer.log(f"Creating container '{name}' with image '{image}'...", "info")
        self.creation_panel.set_loading(True)
        
        def create():
            return self.distrobox_manager.create_container(name, image)
        
        def on_success(result):
            success, message = result
            if success:
                self.log_viewer.log(message, "success")
                self.creation_panel.clear_form()
                self._refresh_containers()
            else:
                self.log_viewer.log(message, "error")
            self.creation_panel.set_loading(False)
        
        def on_error(error):
            self.log_viewer.log(f"Error creating container: {error}", "error")
            self.creation_panel.set_loading(False)
        
        task = AsyncTask(
            target_function=create,
            callback=lambda result: self.root.after(0, on_success, result),
            error_callback=lambda error: self.root.after(0, on_error, error)
        )
        task.start()
    
    def _on_start_container(self):
        """Handle start container action"""
        if not self.selected_container:
            return
        
        name = self.selected_container.name
        self.log_viewer.log(f"Starting container '{name}'...", "info")
        self.control_buttons.set_button_loading('start', True)
        
        def start():
            return self.distrobox_manager.start_container(name)
        
        def on_complete(result):
            success, message = result
            if success:
                self.log_viewer.log(message, "success")
            else:
                self.log_viewer.log(message, "error")
            self.control_buttons.set_button_loading('start', False)
            self._refresh_containers()
        
        def on_error(error):
            self.log_viewer.log(f"Error starting container: {error}", "error")
            self.control_buttons.set_button_loading('start', False)
        
        task = AsyncTask(
            target_function=start,
            callback=lambda result: self.root.after(0, on_complete, result),
            error_callback=lambda error: self.root.after(0, on_error, error)
        )
        task.start()
    
    def _on_stop_container(self):
        """Handle stop container action"""
        if not self.selected_container:
            return
        
        name = self.selected_container.name
        self.log_viewer.log(f"Stopping container '{name}'...", "info")
        self.control_buttons.set_button_loading('stop', True)
        
        def stop():
            return self.distrobox_manager.stop_container(name)
        
        def on_complete(result):
            success, message = result
            if success:
                self.log_viewer.log(message, "success")
            else:
                self.log_viewer.log(message, "error")
            self.control_buttons.set_button_loading('stop', False)
            self._refresh_containers()
        
        def on_error(error):
            self.log_viewer.log(f"Error stopping container: {error}", "error")
            self.control_buttons.set_button_loading('stop', False)
        
        task = AsyncTask(
            target_function=stop,
            callback=lambda result: self.root.after(0, on_complete, result),
            error_callback=lambda error: self.root.after(0, on_error, error)
        )
        task.start()
    
    def _on_delete_container(self):
        """Handle delete container action"""
        if not self.selected_container:
            return
        
        name = self.selected_container.name
        self.log_viewer.log(f"Deleting container '{name}'...", "warning")
        self.control_buttons.set_button_loading('delete', True)
        
        def delete():
            return self.distrobox_manager.delete_container(name, force=True)
        
        def on_complete(result):
            success, message = result
            if success:
                self.log_viewer.log(message, "success")
                self.selected_container = None
                self.control_buttons.update_button_states(None)
            else:
                self.log_viewer.log(message, "error")
            self.control_buttons.set_button_loading('delete', False)
            self._refresh_containers()
        
        def on_error(error):
            self.log_viewer.log(f"Error deleting container: {error}", "error")
            self.control_buttons.set_button_loading('delete', False)
        
        task = AsyncTask(
            target_function=delete,
            callback=lambda result: self.root.after(0, on_complete, result),
            error_callback=lambda error: self.root.after(0, on_error, error)
        )
        task.start()
    
    def _on_open_terminal(self):
        """Handle open terminal action"""
        if not self.selected_container:
            return
        
        name = self.selected_container.name
        self.log_viewer.log(f"Opening terminal for container '{name}'...", "info")
        
        def open_term():
            return self.distrobox_manager.open_terminal(name)
        
        def on_complete(result):
            success, message = result
            if success:
                self.log_viewer.log(message, "success")
            else:
                self.log_viewer.log(message, "error")
        
        def on_error(error):
            self.log_viewer.log(f"Error opening terminal: {error}", "error")
        
        task = AsyncTask(
            target_function=open_term,
            callback=lambda result: self.root.after(0, on_complete, result),
            error_callback=lambda error: self.root.after(0, on_error, error)
        )
        task.start()
    
    def _on_exit(self):
        """Handle application exit"""
        self.logger.info("Application closing")
        self.root.quit()
        self.root.destroy()
    
    def run(self):
        """Run the application"""
        self.logger.info("Application started")
        self.root.mainloop()
