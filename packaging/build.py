#!/usr/bin/env python3
"""
Build script for DistroShelf Python AppImage
This script automates the process of creating an AppImage using PyInstaller and appimagetool.
"""

import os
import sys
import shutil
import subprocess
import urllib.request
import stat
from pathlib import Path

# Configuration
APP_NAME = "DistroBet-shell"
ENTRY_POINT = "src/entry_point.py"
ICON_NAME = "utilities-terminal"  # Using a standard icon for now
DIST_DIR = Path("dist")
BUILD_DIR = Path("build")
APP_DIR = DIST_DIR / f"{APP_NAME}.AppDir"
OUTPUT_NAME = f"{APP_NAME}-x86_64.AppImage"

def check_dependencies():
    """Check if required tools are installed"""
    print("Checking build dependencies...")
    
    # Check for pyinstaller
    if not shutil.which("pyinstaller"):
        print("✗ PyInstaller not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
    
    # Check for appimagetool
    if not shutil.which("appimagetool") and not Path("./appimagetool-x86_64.AppImage").exists():
        print("⚠ appimagetool not found. Downloading...")
        download_appimagetool()

def download_appimagetool():
    """Download appimagetool from GitHub"""
    url = "https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage"
    filename = "appimagetool-x86_64.AppImage"
    
    print(f"Downloading {url}...")
    urllib.request.urlretrieve(url, filename)
    
    # Make executable
    st = os.stat(filename)
    os.chmod(filename, st.st_mode | stat.S_IEXEC)
    print(f"✓ Downloaded {filename}")

def clean_build_dirs():
    """Clean previous build directories"""
    print("Cleaning build directories...")
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    if BUILD_DIR.exists():
        shutil.rmtree(BUILD_DIR)
    
    # Clean spec file
    spec_file = Path(f"{APP_NAME}.spec")
    if spec_file.exists():
        os.remove(spec_file)

def run_pyinstaller():
    """Run PyInstaller to create the standalone executable"""
    print("Running PyInstaller...")
    
    # Determine pyinstaller executable or module
    pyinstaller_cmd = "pyinstaller"
    
    # Try to find pyinstaller in the same directory as the python executable
    python_bin_dir = Path(sys.executable).parent
    possible_pyinstaller = python_bin_dir / "pyinstaller"
    
    if possible_pyinstaller.exists():
        pyinstaller_cmd = str(possible_pyinstaller)
    else:
        # Fallback to module execution if binary not found
        pyinstaller_cmd = [sys.executable, "-m", "PyInstaller"]
        
    cmd = []
    if isinstance(pyinstaller_cmd, list):
        cmd.extend(pyinstaller_cmd)
    else:
        cmd.append(pyinstaller_cmd)
        
    cmd.extend([
        "--noconfirm",
        "--onedir",  # Create a directory (faster startup than --onefile)
        "--windowed",  # No terminal window (GUI app)
        "--name", APP_NAME,
        "--clean",
        "--add-data", f"src{os.pathsep}src",  # Include src package
        # Add hidden imports if needed (e.g., ttkbootstrap themes)
        "--hidden-import", "ttkbootstrap",
        "--hidden-import", "PIL",
        "--hidden-import", "PIL.Image",
        "--hidden-import", "PIL.ImageTk",
        "--hidden-import", "PIL._tkinter_finder",
        str(ENTRY_POINT)
    ])
    
    subprocess.check_call(cmd)
    print("✓ PyInstaller build complete")

def prepare_appdir():
    """Prepare the AppDir structure"""
    print("Preparing AppDir...")
    
    # Move PyInstaller output to AppDir/usr/bin
    app_bin_dir = APP_DIR / "usr" / "bin"
    app_bin_dir.mkdir(parents=True, exist_ok=True)
    
    # The output of pyinstaller --onedir is in dist/APP_NAME
    pyinstaller_output = DIST_DIR / APP_NAME
    
    # Move contents to AppDir/usr/bin
    # We rename the main executable to "distroshelf" for clarity
    shutil.copytree(pyinstaller_output, app_bin_dir / APP_NAME)
    
    # Copy desktop file
    desktop_file = Path("packaging/distroshelf.desktop")
    if not desktop_file.exists():
        print(f"⚠ Desktop file not found at {desktop_file}")
        # Create minimal desktop file
        with open(APP_DIR / f"{APP_NAME}.desktop", "w") as f:
            f.write(f"""[Desktop Entry]
Name={APP_NAME}
Exec={APP_NAME}
Icon={ICON_NAME}
Type=Application
Categories=Utility;
""")
    else:
        shutil.copy(desktop_file, APP_DIR / f"{APP_NAME}.desktop")
    
    # Create AppRun symlink
    # For a simple Python app packaged with PyInstaller, we can just point AppRun to the executable
    # inside usr/bin/APP_NAME/APP_NAME
    
    app_run_path = APP_DIR / "AppRun"
    
    # Create a simple shell script as AppRun
    with open(app_run_path, "w") as f:
        f.write("#!/bin/sh\n")
        f.write(f"exec $APPDIR/usr/bin/{APP_NAME}/{APP_NAME} \"$@\"\n")
    
    # Make AppRun executable
    st = os.stat(app_run_path)
    os.chmod(app_run_path, st.st_mode | stat.S_IEXEC)
    
    # Copy icon (try to find a system icon or download one)
    icon_path = None
    
    # Try system icons
    system_icons = [
        "/usr/share/icons/hicolor/48x48/apps/utilities-terminal.png",
        "/usr/share/icons/Adwaita/48x48/apps/utilities-terminal.png",
        "/usr/share/pixmaps/utilities-terminal.png"
    ]
    
    for icon in system_icons:
        if os.path.exists(icon):
            icon_path = icon
            break
            
    if not icon_path:
        # Check standard locations with glob (CLI might be different)
        # For now, if not found, we'll download one or create a dummy
        print("⚠ System icon not found. Downloading fallback icon...")
        try:
            # Download a terminal icon from a public source (e.g. gnome-terminal icon)
            url = "https://raw.githubusercontent.com/GNOME/gnome-terminal/master/src/org.gnome.Terminal.svg"
            dest = APP_DIR / f"{ICON_NAME}.svg"
            urllib.request.urlretrieve(url, dest)
            print(f"✓ Downloaded fallback icon to {dest}")
        except Exception as e:
            print(f"⚠ Could not download icon: {e}")
            # Create a simple empty file to satisfy requirement (might result in broken icon but valid build)
            with open(APP_DIR / f"{ICON_NAME}.png", "wb") as f:
                # 1x1 transparent pixel png
                f.write(b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82')
            print("✓ Created dummy icon")
    else:
        # Copy found system icon
        dest = APP_DIR / f"{ICON_NAME}.png"
        shutil.copy(icon_path, dest)
        print(f"✓ Copied system icon from {icon_path}")
    
    # Also copy icon to root of AppDir (sometimes required)
    # The standard requires .DirIcon but appimagetool looks for <name>.png matching desktop file Icon entry
    pass

def create_appimage():
    """Generate the AppImage using appimagetool"""
    print("Generating AppImage...")
    
    appimagetool = "appimagetool"
    if Path("./appimagetool-x86_64.AppImage").exists():
        appimagetool = "./appimagetool-x86_64.AppImage"
    
    # Set ARCH environment variable
    env = os.environ.copy()
    env["ARCH"] = "x86_64"
    
    cmd = [
        appimagetool,
        str(APP_DIR),
        OUTPUT_NAME
    ]
    
    try:
        subprocess.check_call(cmd, env=env)
        print(f"✓ AppImage created: {OUTPUT_NAME}")
    except subprocess.CalledProcessError:
        print("✗ Error creating AppImage")
        sys.exit(1)

def main():
    """Main build process"""
    # Ensure we are in project root
    if not Path("packaging").exists():
        print("Error: Please run this script from the project root directory")
        sys.exit(1)
        
    check_dependencies()
    clean_build_dirs()
    run_pyinstaller()
    prepare_appdir()
    create_appimage()
    
    print("\n" + "="*50)
    print(f"Build Success! File: {OUTPUT_NAME}")
    print("="*50)

if __name__ == "__main__":
    main()
