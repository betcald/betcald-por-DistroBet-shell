"""
Control Buttons Widget
Bottom button bar for container operations
"""

import tkinter as tk
import ttkbootstrap as ttk
from tkinter import messagebox
from typing import Dict, Callable, Optional
from ..core.container import Container


class ControlButtons(ttk.Frame):
    """Widget for control buttons"""
    
    def __init__(self, parent, callbacks: Dict[str, Callable]):
        """
        Initialize control buttons
        
        Args:
            parent: Parent widget
            callbacks: Dictionary mapping button names to callback functions
                      Expected keys: 'start', 'stop', 'delete', 'terminal', 'exit'
        """
        super().__init__(parent)
        
        self.callbacks = callbacks
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the UI components"""
        # Left side buttons (container operations)
        left_frame = ttk.Frame(self)
        left_frame.pack(side=tk.LEFT, padx=10, pady=10)
        
        self.start_button = ttk.Button(
            left_frame,
            text="▶ Start",
            command=self._on_start,
            bootstyle="success",
            width=12,
            state=tk.DISABLED
        )
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = ttk.Button(
            left_frame,
            text="⏸ Stop",
            command=self._on_stop,
            bootstyle="warning",
            width=12,
            state=tk.DISABLED
        )
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        self.delete_button = ttk.Button(
            left_frame,
            text="🗑 Delete",
            command=self._on_delete,
            bootstyle="danger",
            width=12,
            state=tk.DISABLED
        )
        self.delete_button.pack(side=tk.LEFT, padx=5)
        
        self.terminal_button = ttk.Button(
            left_frame,
            text="⌨ Terminal",
            command=self._on_terminal,
            bootstyle="info",
            width=12,
            state=tk.DISABLED
        )
        self.terminal_button.pack(side=tk.LEFT, padx=5)
        
        # Right side buttons (app operations)
        right_frame = ttk.Frame(self)
        right_frame.pack(side=tk.RIGHT, padx=10, pady=10)
        
        self.refresh_button = ttk.Button(
            right_frame,
            text="🔄 Refresh",
            command=self._on_refresh,
            bootstyle="primary",
            width=12
        )
        self.refresh_button.pack(side=tk.RIGHT, padx=5)
        
        self.exit_button = ttk.Button(
            right_frame,
            text="Exit",
            command=self._on_exit,
            bootstyle="secondary",
            width=12
        )
        self.exit_button.pack(side=tk.RIGHT, padx=5)
    
    def _on_start(self):
        """Handle start button click"""
        if 'start' in self.callbacks:
            self.callbacks['start']()
    
    def _on_stop(self):
        """Handle stop button click"""
        if 'stop' in self.callbacks:
            self.callbacks['stop']()
    
    def _on_delete(self):
        """Handle delete button click with confirmation"""
        # Show confirmation dialog
        result = messagebox.askyesno(
            "Confirm Deletion",
            "Are you sure you want to delete this container?\n\n"
            "This action cannot be undone.",
            icon=messagebox.WARNING
        )
        
        if result and 'delete' in self.callbacks:
            self.callbacks['delete']()
    
    def _on_terminal(self):
        """Handle terminal button click"""
        if 'terminal' in self.callbacks:
            self.callbacks['terminal']()
    
    def _on_refresh(self):
        """Handle refresh button click"""
        if 'refresh' in self.callbacks:
            self.callbacks['refresh']()
    
    def _on_exit(self):
        """Handle exit button click"""
        if 'exit' in self.callbacks:
            self.callbacks['exit']()
    
    def update_button_states(self, selected_container: Optional[Container]):
        """
        Update button states based on selected container
        
        Args:
            selected_container: Currently selected container or None
        """
        if selected_container is None:
            # No selection - disable all container operation buttons
            self.start_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.DISABLED)
            self.delete_button.config(state=tk.DISABLED)
            self.terminal_button.config(state=tk.DISABLED)
        else:
            # Enable buttons based on container status
            if selected_container.is_running():
                self.start_button.config(state=tk.DISABLED)
                self.stop_button.config(state=tk.NORMAL)
            else:
                self.start_button.config(state=tk.NORMAL)
                self.stop_button.config(state=tk.DISABLED)
            
            # Delete and terminal always enabled when container is selected
            self.delete_button.config(state=tk.NORMAL)
            self.terminal_button.config(state=tk.NORMAL)
    
    def set_button_loading(self, button_name: str, is_loading: bool):
        """
        Set loading state for a specific button
        
        Args:
            button_name: Name of button ('start', 'stop', 'delete', 'terminal')
            is_loading: True to disable button, False to enable
        """
        button_map = {
            'start': self.start_button,
            'stop': self.stop_button,
            'delete': self.delete_button,
            'terminal': self.terminal_button
        }
        
        if button_name in button_map:
            button = button_map[button_name]
            if is_loading:
                button.config(state=tk.DISABLED)
            else:
                button.config(state=tk.NORMAL)
