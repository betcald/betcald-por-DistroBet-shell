#!/usr/bin/env python3
"""
DistroShelf Python Clone - Main Entry Point
Handles virtual environment setup and application launch
"""

import os
import sys
import subprocess
import venv
from pathlib import Path


class VenvManager:
    """Manages virtual environment creation and activation"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.venv_dir = self.project_root / "venv"
        self.requirements_file = self.project_root / "requirements.txt"
    
    def is_in_venv(self) -> bool:
        """Check if currently running in a virtual environment"""
        return hasattr(sys, 'real_prefix') or (
            hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix
        )
    
    def create_venv(self):
        """Create a virtual environment"""
        print(f"Creating virtual environment at {self.venv_dir}...")
        venv.create(self.venv_dir, with_pip=True)
        print("✓ Virtual environment created")
    
    def get_venv_python(self) -> Path:
        """Get path to Python executable in venv"""
        if sys.platform == "win32":
            return self.venv_dir / "Scripts" / "python.exe"
        else:
            return self.venv_dir / "bin" / "python"
    
    def install_requirements(self):
        """Install requirements in the virtual environment"""
        if not self.requirements_file.exists():
            print("⚠ requirements.txt not found, skipping dependency installation")
            return
        
        print("Installing dependencies from requirements.txt...")
        python_exe = self.get_venv_python()
        
        result = subprocess.run(
            [str(python_exe), "-m", "pip", "install", "-r", str(self.requirements_file)],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print("✓ Dependencies installed successfully")
        else:
            print(f"✗ Error installing dependencies:\n{result.stderr}")
            sys.exit(1)
    
    def relaunch_in_venv(self):
        """Relaunch the script in the virtual environment"""
        python_exe = self.get_venv_python()
        print(f"Relaunching in virtual environment...")
        
        # Relaunch with same arguments
        os.execv(str(python_exe), [str(python_exe)] + sys.argv)
    
    def setup(self):
        """Main setup routine"""
        if self.is_in_venv():
            # Already in venv, proceed normally
            return True
        
        # Not in venv, need to create/activate
        if not self.venv_dir.exists():
            self.create_venv()
            self.install_requirements()
        
        # Relaunch in venv
        self.relaunch_in_venv()
        return False  # This line won't be reached due to execv


def main():
    """Main application entry point"""
    # Setup virtual environment
    venv_manager = VenvManager()
    if not venv_manager.setup():
        # If setup returns False, we're relaunching
        return
    
    # Now we're in the venv, import and run the application
    try:
        from src.core.dependency_checker import DependencyChecker
        from src.gui.main_window import MainWindow
        
        # Check system dependencies
        print("Checking system dependencies...")
        checker = DependencyChecker()
        is_ok, missing = checker.verify_all_dependencies()
        
        if not is_ok:
            print("\n" + "="*60)
            print("⚠ MISSING DEPENDENCIES DETECTED")
            print("="*60)
            instructions = checker.get_installation_instructions()
            for dep in missing:
                print(f"\n✗ Missing: {dep}")
                if dep in instructions:
                    print(f"  Installation: {instructions[dep]}")
            print("\nPlease install the missing dependencies and try again.")
            print("="*60)
            sys.exit(1)
        
        print("✓ All dependencies satisfied")
        print("\nLaunching DistroBet-shell...")
        
        # Launch the GUI
        app = MainWindow()
        app.run()
        
    except ImportError as e:
        print(f"✗ Error importing application modules: {e}")
        print("Make sure all required files are present in the src/ directory")
        sys.exit(1)
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
