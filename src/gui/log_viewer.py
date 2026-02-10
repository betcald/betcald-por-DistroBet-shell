"""
Log Viewer Widget
Right panel for displaying operation logs
"""

import tkinter as tk
from tkinter import scrolledtext
import ttkbootstrap as ttk
from datetime import datetime
from typing import Literal


class LogViewer(ttk.Frame):
    """Widget for displaying application logs"""
    
    # Color tags for different log levels
    COLORS = {
        "info": "#FFFFFF",
        "success": "#00FF00",
        "error": "#FF4444",
        "warning": "#FFAA00",
        "debug": "#AAAAAA"
    }
    
    MAX_LINES = 1000  # Maximum number of lines to keep
    
    def __init__(self, parent):
        """
        Initialize log viewer
        
        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        
        self._line_count = 0  # Initialize before _setup_ui
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the UI components"""
        # Title label
        title = ttk.Label(
            self,
            text="Activity Log",
            font=("Helvetica", 12, "bold")
        )
        title.pack(pady=(0, 5), anchor="w")
        
        # Scrolled text widget
        self.text_widget = scrolledtext.ScrolledText(
            self,
            wrap=tk.WORD,
            width=40,
            height=25,
            bg="#1E1E1E",
            fg="#FFFFFF",
            font=("Consolas", 9),
            state=tk.DISABLED
        )
        self.text_widget.pack(fill=tk.BOTH, expand=True)
        
        # Configure color tags
        for level, color in self.COLORS.items():
            self.text_widget.tag_config(level, foreground=color)
        
        # Add initial message
        self.log("Application started", "info")
    
    def log(self, message: str, level: Literal["info", "success", "error", "warning", "debug"] = "info"):
        """
        Add a log message
        
        Args:
            message: Message to log
            level: Log level (info, success, error, warning, debug)
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}\n"
        
        # Enable editing
        self.text_widget.config(state=tk.NORMAL)
        
        # Insert message with color tag
        self.text_widget.insert(tk.END, formatted_message, level)
        self._line_count += 1
        
        # Trim if too many lines
        if self._line_count > self.MAX_LINES:
            self.text_widget.delete("1.0", "2.0")
            self._line_count -= 1
        
        # Disable editing
        self.text_widget.config(state=tk.DISABLED)
        
        # Auto-scroll to bottom
        self._auto_scroll()
    
    def _auto_scroll(self):
        """Automatically scroll to the bottom"""
        self.text_widget.see(tk.END)
    
    def clear(self):
        """Clear all log messages"""
        self.text_widget.config(state=tk.NORMAL)
        self.text_widget.delete("1.0", tk.END)
        self._line_count = 0
        self.text_widget.config(state=tk.DISABLED)
        self.log("Log cleared", "info")
