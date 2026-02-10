"""
Distrobox Manager
Wrapper for distrobox CLI operations
"""

import subprocess
import re
import platform
import shutil
from typing import List, Tuple, Optional
from .container import Container


class DistroboxManager:
    """Manages distrobox operations via CLI"""
    
    def __init__(self):
        self.distrobox_cmd = "distrobox"
        self._available_images_cache = None
    
    def _run_command(self, args: List[str], timeout: int = 30) -> Tuple[bool, str, str]:
        """
        Run a distrobox command
        
        Args:
            args: Command arguments (without 'distrobox' prefix)
            timeout: Command timeout in seconds
            
        Returns:
            tuple: (success: bool, stdout: str, stderr: str)
        """
        try:
            result = subprocess.run(
                [self.distrobox_cmd] + args,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            success = result.returncode == 0
            return (success, result.stdout, result.stderr)
            
        except subprocess.TimeoutExpired:
            return (False, "", f"Command timed out after {timeout} seconds")
        except FileNotFoundError:
            return (False, "", "distrobox command not found")
        except Exception as e:
            return (False, "", str(e))
    
    def list_containers(self) -> List[Container]:
        """
        List all distrobox containers
        
        Returns:
            List of Container objects
        """
        success, stdout, stderr = self._run_command(["list", "--no-color"])
        
        if not success:
            return []
        
        containers = []
        lines = stdout.strip().split('\n')
        
        # Skip header line if present
        for line in lines[1:] if len(lines) > 1 else lines:
            if not line.strip():
                continue
            
            # Parse line format: ID | NAME | STATUS | IMAGE
            # Example: 12345 | fedora-41 | Up | quay.io/fedora/fedora:41
            parts = [p.strip() for p in line.split('|')]
            
            if len(parts) >= 4:
                container = Container(
                    id=parts[0],
                    name=parts[1],
                    status=parts[2],
                    image=parts[3]
                )
                containers.append(container)
            elif len(parts) >= 3:
                # Sometimes ID might be missing
                container = Container(
                    name=parts[0],
                    status=parts[1],
                    image=parts[2]
                )
                containers.append(container)
        
        return containers
    
    def get_available_images(self, force_refresh: bool = False) -> List[str]:
        """
        Get list of available container images
        
        Args:
            force_refresh: Force refresh of cached images
            
        Returns:
            List of image names
        """
        if self._available_images_cache is not None and not force_refresh:
            return self._available_images_cache
        
        success, stdout, stderr = self._run_command(["create", "-C"], timeout=60)
        
        if not success:
            return []
        
        images = []
        lines = stdout.strip().split('\n')
        
        for line in lines:
            if not line.strip():
                continue
            
            # Each line has format: "image_name    registry_url"
            # Extract the first column (image name)
            match = re.match(r'^(\S+)', line)
            if match:
                image_name = match.group(1)
                # Filter out header or separator lines
                if not image_name.startswith('-') and image_name.lower() != 'image':
                    images.append(image_name)
        
        # Cache the results
        self._available_images_cache = sorted(set(images))
        return self._available_images_cache
    
    def create_container(self, name: str, image: str, additional_flags: List[str] = None) -> Tuple[bool, str]:
        """
        Create a new distrobox container
        
        Args:
            name: Container name
            image: Image to use
            additional_flags: Additional flags to pass to distrobox create
            
        Returns:
            tuple: (success: bool, message: str)
        """
        if not name or not image:
            return (False, "Container name and image are required")
        
        args = ["create", "--name", name, "--image", image, "--yes"]
        
        if additional_flags:
            args.extend(additional_flags)
        
        success, stdout, stderr = self._run_command(args, timeout=600)
        
        if success:
            return (True, f"Container '{name}' created successfully")
        else:
            error_msg = stderr if stderr else stdout
            return (False, f"Failed to create container: {error_msg}")
    
    def start_container(self, name: str) -> Tuple[bool, str]:
        """
        Start a distrobox container
        
        Args:
            name: Container name
            
        Returns:
            tuple: (success: bool, message: str)
        """
        # Distrobox doesn't have explicit "start" command
        # Containers start when you enter them
        # We can use podman/docker to start the underlying container
        
        # First, try to get the container runtime
        runtime = self._get_container_runtime()
        if not runtime:
            return (False, "No container runtime (podman/docker) found")
        
        try:
            result = subprocess.run(
                [runtime, "start", name],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                return (True, f"Container '{name}' started successfully")
            else:
                return (False, f"Failed to start container: {result.stderr}")
                
        except Exception as e:
            return (False, f"Error starting container: {str(e)}")
    
    def stop_container(self, name: str) -> Tuple[bool, str]:
        """
        Stop a distrobox container
        
        Args:
            name: Container name
            
        Returns:
            tuple: (success: bool, message: str)
        """
        # Use podman/docker directly instead of distrobox stop for better reliability
        runtime = self._get_container_runtime()
        if not runtime:
            return (False, "No container runtime (podman/docker) found")
        
        try:
            result = subprocess.run(
                [runtime, "stop", name],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                return (True, f"Container '{name}' stopped successfully")
            else:
                return (False, f"Failed to stop container: {result.stderr}")
                
        except Exception as e:
            return (False, f"Error stopping container: {str(e)}")
    
    def delete_container(self, name: str, force: bool = False) -> Tuple[bool, str]:
        """
        Delete a distrobox container
        
        Args:
            name: Container name
            force: Force deletion
            
        Returns:
            tuple: (success: bool, message: str)
        """
        args = ["rm", name]
        if force:
            args.append("--force")
        
        success, stdout, stderr = self._run_command(args, timeout=60)
        
        if success:
            return (True, f"Container '{name}' deleted successfully")
        else:
            error_msg = stderr if stderr else stdout
            return (False, f"Failed to delete container: {error_msg}")
    
    def open_terminal(self, name: str) -> Tuple[bool, str]:
        """
        Open a terminal in the specified container
        
        Args:
            name: Container name
            
        Returns:
            tuple: (success: bool, message: str)
        """
        terminal = self._get_terminal_emulator()
        
        if not terminal:
            return (False, "No suitable terminal emulator found")
        
        try:
            # Build the command arguments
            # Most terminals (alacritty, kitty, gnome-terminal, etc.) support -e followed by command and args
            
            if platform.system() == "Windows":
                # On Windows (WSL), use wsl.exe
                subprocess.Popen(
                    ["wsl.exe", self.distrobox_cmd, "enter", name],
                    start_new_session=True
                )
            else:
                # On Linux/Unix, use detected terminal emulator
                # Split command into parts so it's not treated as a single filename
                cmd = [terminal]
                
                # Check for specific terminal behaviors
                if "gnome-terminal" in terminal:
                    # gnome-terminal uses -- command args
                    cmd.extend(["--", self.distrobox_cmd, "enter", name])
                elif "konsole" in terminal:
                     # konsole uses -e command args
                    cmd.extend(["-e", self.distrobox_cmd, "enter", name])
                elif "xfce4-terminal" in terminal:
                    # xfce4-terminal uses -x command args
                    cmd.extend(["-x", self.distrobox_cmd, "enter", name])
                elif "terminator" in terminal:
                    # terminator uses -x command args
                    cmd.extend(["-x", self.distrobox_cmd, "enter", name])
                else:
                    # alacritty, kitty, foot, etc. use -e command args
                    cmd.extend(["-e", self.distrobox_cmd, "enter", name])
                
                subprocess.Popen(cmd, start_new_session=True)
            
            return (True, f"Terminal opened for container '{name}'")
            
        except Exception as e:
            return (False, f"Failed to open terminal: {str(e)}")
    
    def get_container_status(self, name: str) -> Optional[str]:
        """
        Get the status of a specific container
        
        Args:
            name: Container name
            
        Returns:
            Status string or None if not found
        """
        containers = self.list_containers()
        for container in containers:
            if container.name == name:
                return container.status
        return None
    
    def _get_container_runtime(self) -> Optional[str]:
        """
        Detect available container runtime
        
        Returns:
            "podman", "docker", or None
        """
        if shutil.which("podman"):
            return "podman"
        elif shutil.which("docker"):
            return "docker"
        return None
    
    def _get_terminal_emulator(self) -> Optional[str]:
        """
        Detect available terminal emulator
        
        Returns:
            Terminal command or None
        """
        # List of terminal emulators to try (in order of preference)
        terminals = [
            "alacritty",
            "kitty",
            "foot",
            "wezterm",
            "gnome-terminal",
            "konsole",
            "xfce4-terminal",
            "mate-terminal",
            "terminator",
            "tilix",
            "xterm",
            "urxvt",
            "rxvt",
        ]
        
        for term in terminals:
            if shutil.which(term):
                return term
        
        # Fallback to x-terminal-emulator on Debian-based systems
        if shutil.which("x-terminal-emulator"):
            return "x-terminal-emulator"
        
        return None
