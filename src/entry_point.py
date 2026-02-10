#!/usr/bin/env python3
"""
DistroShelf Python Clone - Compiled Entry Point
This entry point is used when the application is frozen (e.g., PyInstaller)
and doesn't need virtual environment management.
"""

import sys
import os

def main():
    """Main application entry point for compiled app"""
    try:
        # Import core modules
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
            # In a GUI app, we might want to show a message box here before exiting
            # But for now, we'll just print to stderr/stdout
            sys.exit(1)
        
        print("✓ All dependencies satisfied")
        print("\nLaunching DistroBet-shell (AppImage)...")
        
        # Launch the GUI
        app = MainWindow()
        app.run()
        
    except ImportError as e:
        print(f"✗ Error importing application modules: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
