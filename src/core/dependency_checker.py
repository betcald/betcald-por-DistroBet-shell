"""
Dependency Checker Module
Verifies system dependencies and provides installation guidance
"""

import platform
import subprocess
import shutil
from typing import Tuple, List, Dict, Optional


class DependencyChecker:
    """Check for required system dependencies and provide installation instructions"""
    
    def __init__(self):
        self.os_type = self.get_os_type()
    
    def get_os_type(self) -> str:
        """
        Detect the operating system
        
        Returns:
            str: "linux", "windows", or "darwin" (macOS)
        """
        system = platform.system().lower()
        if system == "linux":
            return "linux"
        elif system == "windows":
            return "windows"
        elif system == "darwin":
            return "darwin"
        else:
            return "unknown"
    
    def get_linux_distro(self) -> str:
        """
        Detect Linux distribution
        
        Returns:
            str: Distribution name (arch, ubuntu, fedora, debian, etc.)
        """
        try:
            # Try to read /etc/os-release
            with open('/etc/os-release', 'r') as f:
                lines = f.readlines()
                for line in lines:
                    if line.startswith('ID='):
                        distro = line.split('=')[1].strip().strip('"').lower()
                        return distro
        except:
            pass
        
        return "unknown"
    
    def check_command_exists(self, command: str) -> bool:
        """
        Check if a command exists in PATH
        
        Args:
            command: Command name to check
            
        Returns:
            bool: True if command exists, False otherwise
        """
        return shutil.which(command) is not None
    
    def check_distrobox(self) -> bool:
        """
        Check if distrobox is installed
        
        Returns:
            bool: True if installed, False otherwise
        """
        return self.check_command_exists("distrobox")
    
    def check_container_runtime(self) -> Optional[str]:
        """
        Check for container runtime (podman or docker)
        
        Returns:
            str: "podman", "docker", or None if neither is found
        """
        if self.check_command_exists("podman"):
            return "podman"
        elif self.check_command_exists("docker"):
            return "docker"
        else:
            return None
    
    def check_wsl(self) -> bool:
        """
        Check if running in WSL (Windows Subsystem for Linux)
        
        Returns:
            bool: True if in WSL, False otherwise
        """
        try:
            with open('/proc/version', 'r') as f:
                return 'microsoft' in f.read().lower()
        except:
            return False
    
    def get_installation_instructions(self) -> Dict[str, str]:
        """
        Get installation instructions for missing dependencies
        
        Returns:
            dict: Mapping of dependency name to installation command
        """
        instructions = {}
        
        if self.os_type == "linux":
            distro = self.get_linux_distro()
            
            # Distrobox installation
            if distro == "arch":
                instructions["distrobox"] = "sudo pacman -S distrobox"
                instructions["podman"] = "sudo pacman -S podman"
            elif distro in ["ubuntu", "debian", "linuxmint"]:
                instructions["distrobox"] = (
                    "curl -s https://raw.githubusercontent.com/89luca89/distrobox/main/install | "
                    "sudo sh"
                )
                instructions["podman"] = "sudo apt update && sudo apt install -y podman"
            elif distro == "fedora":
                instructions["distrobox"] = "sudo dnf install -y distrobox"
                instructions["podman"] = "sudo dnf install -y podman"
            elif distro in ["centos", "rhel", "rocky", "almalinux"]:
                instructions["distrobox"] = "sudo dnf install -y distrobox"
                instructions["podman"] = "sudo dnf install -y podman"
            else:
                # Generic Linux
                instructions["distrobox"] = (
                    "curl -s https://raw.githubusercontent.com/89luca89/distrobox/main/install | "
                    "sudo sh"
                )
                instructions["podman"] = "Check your distribution's package manager for 'podman'"
            
            instructions["docker"] = instructions["podman"]  # Alternative
        
        elif self.os_type == "windows":
            instructions["wsl2"] = (
                "1. Open PowerShell as Administrator\n"
                "2. Run: wsl --install\n"
                "3. Restart your computer\n"
                "4. Run this application again from within WSL"
            )
            instructions["distrobox"] = (
                "From within WSL:\n"
                "curl -s https://raw.githubusercontent.com/89luca89/distrobox/main/install | sudo sh"
            )
            instructions["podman"] = (
                "From within WSL:\n"
                "sudo apt update && sudo apt install -y podman"
            )
        
        elif self.os_type == "darwin":
            instructions["distrobox"] = (
                "brew install distrobox\n"
                "Note: Distrobox support on macOS is experimental"
            )
            instructions["podman"] = "brew install podman"
        
        return instructions
    
    def verify_all_dependencies(self) -> Tuple[bool, List[str]]:
        """
        Verify all required dependencies are installed
        
        Returns:
            tuple: (all_ok: bool, missing_dependencies: List[str])
        """
        missing = []
        
        # Special handling for Windows
        if self.os_type == "windows":
            if not self.check_wsl():
                missing.append("wsl2")
                return (False, missing)
        
        # Check distrobox
        if not self.check_distrobox():
            missing.append("distrobox")
        
        # Check container runtime
        runtime = self.check_container_runtime()
        if runtime is None:
            missing.append("podman")  # Prefer podman
        
        return (len(missing) == 0, missing)
    
    def get_system_info(self) -> Dict[str, str]:
        """
        Get detailed system information
        
        Returns:
            dict: System information
        """
        info = {
            "os": self.os_type,
            "platform": platform.platform(),
            "python_version": platform.python_version(),
        }
        
        if self.os_type == "linux":
            info["distro"] = self.get_linux_distro()
            info["wsl"] = str(self.check_wsl())
        
        runtime = self.check_container_runtime()
        if runtime:
            info["container_runtime"] = runtime
            # Get version
            try:
                result = subprocess.run(
                    [runtime, "--version"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if result.returncode == 0:
                    info[f"{runtime}_version"] = result.stdout.strip()
            except:
                pass
        
        if self.check_distrobox():
            info["distrobox"] = "installed"
            try:
                result = subprocess.run(
                    ["distrobox", "version"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if result.returncode == 0:
                    info["distrobox_version"] = result.stdout.strip()
            except:
                pass
        
        return info
