# DistroShelf Python Clone

A cross-platform GUI application for managing Distrobox containers, built with Python, tkinter, and ttkbootstrap.

## Features

- ✅ **Cross-platform**: Works on Linux and Windows (via WSL2)
- ✅ **Autonomous**: Auto-detects dependencies and provides installation instructions
- ✅ **Virtual Environment**: Automatically creates and manages its own venv
- ✅ **Modern GUI**: Built with ttkbootstrap for a sleek, dark-themed interface
- ✅ **Multi-threaded**: Non-blocking operations keep the GUI responsive
- ✅ **Container Management**: Create, start, stop, delete containers
- ✅ **Terminal Integration**: Open terminals directly in containers
- ✅ **Real-time Logs**: Activity log viewer with color-coded messages

## Requirements

### System Dependencies

- **Linux**: distrobox, podman (or docker)
- **Windows**: WSL2, distrobox (inside WSL), podman (inside WSL)

### Python

- Python 3.8 or higher
- tkinter (usually included with Python)

## Installation

1. Clone or download this repository
2. Navigate to the project directory
3. Run the application:

```bash
python main.py
```

The application will automatically:
- Create a virtual environment if needed
- Install Python dependencies (ttkbootstrap)
- Check for system dependencies (distrobox, podman/docker)
- Provide installation instructions if anything is missing

## Usage

### First Launch

On first launch, the application will:
1. Check if you're in a virtual environment
2. Create one if needed and install dependencies
3. Verify system dependencies (distrobox, podman)
4. Show installation instructions if dependencies are missing

### Creating a Container

1. Select an image from the dropdown in the center panel
2. Enter a unique name for your container
3. Click "Create Container"
4. Wait for the creation to complete (watch the log viewer)

### Managing Containers

- **Start**: Select a stopped container and click "▶ Start"
- **Stop**: Select a running container and click "⏸ Stop"
- **Delete**: Select a container and click "🗑 Delete" (confirmation required)
- **Terminal**: Select a container and click "⌨ Terminal" to open a terminal session

### Container List

The left panel shows all your containers with:
- **Green**: Running containers
- **Red**: Stopped/exited containers
- **Yellow**: Created but not started containers

### Activity Log

The right panel shows all operations with timestamps and color-coded messages:
- **White**: Info messages
- **Green**: Success messages
- **Red**: Error messages
- **Yellow**: Warning messages

## Project Structure

```
drive-contenedores-python/
├── main.py                      # Entry point
├── requirements.txt             # Python dependencies
├── src/
│   ├── core/
│   │   ├── dependency_checker.py    # OS & dependency detection
│   │   ├── distrobox_manager.py     # Distrobox CLI wrapper
│   │   └── container.py             # Container model
│   ├── gui/
│   │   ├── main_window.py           # Main application window
│   │   ├── container_list.py        # Container list widget
│   │   ├── creation_panel.py        # Creation form widget
│   │   ├── log_viewer.py            # Log viewer widget
│   │   └── control_buttons.py       # Control buttons widget
│   └── utils/
│       ├── threading_helper.py      # Threading utilities
│       └── logger.py                # Logging configuration
└── README.md
```

## Supported Distributions

The application supports all distributions available in Distrobox, including:

- Fedora (38, 39, 40, 41, 42, 43, rawhide)
- Ubuntu (14.04, 16.04, 18.04, 20.04, 22.04, 24.04)
- Debian (stable, testing, unstable)
- Arch Linux
- Alpine Linux
- CentOS Stream
- Rocky Linux
- AlmaLinux
- OpenSUSE
- Gentoo
- Kali Linux
- And many more...

## OS-Specific Installation Instructions

### Arch Linux

```bash
sudo pacman -S distrobox podman
```

### Ubuntu/Debian

```bash
sudo apt update
sudo apt install -y podman
curl -s https://raw.githubusercontent.com/89luca89/distrobox/main/install | sudo sh
```

### Fedora

```bash
sudo dnf install -y distrobox podman
```

### Windows (WSL2)

1. Install WSL2:
```powershell
wsl --install
```

2. Inside WSL, install dependencies:
```bash
sudo apt update
sudo apt install -y podman
curl -s https://raw.githubusercontent.com/89luca89/distrobox/main/install | sudo sh
```

## Troubleshooting

### "No suitable terminal emulator found"

The application tries to detect your terminal emulator automatically. Supported terminals (in order of preference):
- alacritty, kitty, foot, wezterm
- gnome-terminal, konsole, xfce4-terminal
- mate-terminal, terminator, tilix
- xterm, urxvt, rxvt

Install one of these terminal emulators if you don't have any.

### "distrobox command not found"

Follow the installation instructions provided by the application for your operating system.

### GUI doesn't appear

Make sure you have tkinter installed:

**Arch Linux:**
```bash
sudo pacman -S tk
```

**Ubuntu/Debian:**
```bash
sudo apt install python3-tk
```

## License

This project is open source and available for educational and personal use.

## Credits

Inspired by [DistroShelf](https://github.com/ranfdev/DistroShelf) by ranfdev.

Built with:
- [Distrobox](https://distrobox.it/)
- [ttkbootstrap](https://ttkbootstrap.readthedocs.io/)
- Python tkinter
