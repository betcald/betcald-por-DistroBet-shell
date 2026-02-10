"""
Container List Widget
Left panel displaying all containers
"""

import tkinter as tk
import ttkbootstrap as ttk
from typing import List, Callable, Optional
from ..core.container import Container


class ContainerList(ttk.Frame):
    """Widget for displaying list of containers"""
    
    def __init__(self, parent, on_select_callback: Optional[Callable] = None):
        """
        Initialize container list
        
        Args:
            parent: Parent widget
            on_select_callback: Callback function when container is selected
        """
        super().__init__(parent)
        
        self.on_select_callback = on_select_callback
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the UI components"""
        # Title label
        title = ttk.Label(
            self,
            text="Containers",
            font=("Helvetica", 12, "bold")
        )
        title.pack(pady=(0, 5), anchor="w")
        
        # Create treeview with scrollbar
        tree_frame = ttk.Frame(self)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Treeview
        self.tree = ttk.Treeview(
            tree_frame,
            columns=("status",),
            show="tree headings",
            selectmode="browse",
            yscrollcommand=scrollbar.set,
            height=20
        )
        
        # Configure columns
        self.tree.heading("#0", text="Name")
        self.tree.heading("status", text="Status")
        
        self.tree.column("#0", width=150, minwidth=100)
        self.tree.column("status", width=100, minwidth=80)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.tree.yview)
        
        # Configure tags for status colors
        self.tree.tag_configure("running", foreground="#00FF00")
        self.tree.tag_configure("stopped", foreground="#FF4444")
        self.tree.tag_configure("created", foreground="#FFAA00")
        self.tree.tag_configure("exited", foreground="#FF4444")
        
        # Bind selection event
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
    
    def _on_select(self, event):
        """Handle selection event"""
        if self.on_select_callback:
            selected = self.get_selected()
            self.on_select_callback(selected)
    
    def refresh(self, containers: List[Container]):
        """
        Refresh the container list
        
        Args:
            containers: List of Container objects
        """
        # Save current selection
        selected_name = None
        current_selection = self.get_selected()
        if current_selection:
            selected_name = current_selection.name
        
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Add containers
        item_to_select = None
        for container in containers:
            # Determine tag based on status
            status_lower = container.status.lower()
            if "up" in status_lower or "running" in status_lower:
                tag = "running"
            elif "stop" in status_lower or "exit" in status_lower:
                tag = "stopped"
            elif "created" in status_lower:
                tag = "created"
            else:
                tag = ""
            
            # Insert into tree
            item_id = self.tree.insert(
                "",
                tk.END,
                text=container.name,
                values=(container.status,),
                tags=(tag,)
            )
            
            # Remember this item if it was previously selected
            if selected_name and container.name == selected_name:
                item_to_select = item_id
        
        # Restore selection if the container still exists
        if item_to_select:
            self.tree.selection_set(item_to_select)
            self.tree.see(item_to_select)  # Scroll to make it visible
    
    def get_selected(self) -> Optional[Container]:
        """
        Get the currently selected container
        
        Returns:
            Container object or None if no selection
        """
        selection = self.tree.selection()
        if not selection:
            return None
        
        item = selection[0]
        name = self.tree.item(item, "text")
        status = self.tree.item(item, "values")[0]
        
        # Create a basic Container object
        # (we don't have image/id info in the tree, would need to fetch from manager)
        return Container(name=name, status=status, image="")
    
    def clear_selection(self):
        """Clear the current selection"""
        self.tree.selection_remove(self.tree.selection())
