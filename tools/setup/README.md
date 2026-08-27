# Environment Setup

This folder contains the first-run environment helper for NucleoBench.

## Purpose

`setup_environment.py` checks whether the current machine can run the project. It reports Python, pip, required packages, PyTorch/CUDA status, hardware capacity, disk space, and key project folders.

The tool uses only Python standard library modules, so it can run before the project dependencies are installed.

## Basic Check

From the repository root:

```powershell
py tools\setup\setup_environment.py
```

This command does not install anything. It only prints a report.

## Install Missing Non-Torch Packages

```powershell
py tools\setup\setup_environment.py --install
```

The tool asks for confirmation before installing anything. It installs only the packages listed in `tools/setup/requirements.txt`.

PyTorch is intentionally not installed automatically because CPU and CUDA builds depend on the target machine. If PyTorch is missing, install it manually using the official selector:

```text
https://pytorch.org/get-started/locally/
```

## Checked Packages

- `numpy`
- `Pillow`
- `opencv-python`
- `scipy`
- `matplotlib`

PyTorch is checked separately.

## Typical First-Run Flow

```powershell
py tools\setup\setup_environment.py
py tools\setup\setup_environment.py --install
py main.py
```
