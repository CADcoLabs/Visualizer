# Document Generated: 2025-09-16 12:38 PM

# Testing Environment Guideline for New_UI Project

This document provides guidelines for setting up and running the test suite for the `New_UI` project in a stable environment, specifically recommending **Windows Subsystem for Linux (WSL)** or **Git Bash**.

## 1. Problem Statement

During test execution on native Windows environments, a persistent `Windows fatal exception: access violation` error has been observed. This low-level memory access violation occurs during test collection, particularly when `unittest.mock` interacts with PySide6 and potentially `pywin32` components. This issue prevents the reliable execution of the full test suite and is indicative of an environmental incompatibility rather than a bug in the Python application code.

## 2. Project Development Progress

Before addressing the testing environment, it's important to note the significant development progress already made on the project, specifically regarding the recommendations from `EXECUTION_SUMMARY_AND_RECOMMENDATIONS.md`.

### A. Priority 1: Orchestrator Update (Completed)

The `MasterStairOrchestrator` has been successfully updated to handle critical data integration.

*   **Action**: The `TreadModule` now exposes its calculated geometry data (`tread_data_list`).
*   **Result**: The `MasterStairOrchestrator` captures this `tread_data_list` after the `TreadModule`'s execution and injects it into the configuration passed to the `VerticalPicketModule`. This ensures the `VerticalPicketModule` receives the necessary pre-calculated tread information for its operations, aligning with the project's modular independence principles.

### B. Priority 2: Placeholder Components Implementation (Completed)

The foundational structure for new modules has been established, enabling a test-driven development approach.

*   **Action**: Placeholder components for the `HorizontalPicketModule` were moved from test files into their dedicated module files.
*   **New Files Created**:
    *   `modules/components/horizontal_picket_calculation_component.py`
    *   `modules/components/horizontal_picket_geometry_component.py`
    *   `modules/components/horizontal_picket_compliance_component.py`
*   **Result**: This provides a clear scaffold for future development, allowing the implementation of actual logic within these components, guided by their existing test files.

These completed tasks represent significant progress in the project's architecture and module integration, and their functionality is ready for validation in a stable testing environment.

## 3. Recommended Testing Environments

To ensure stable and reliable test execution, it is highly recommended to run the test suite within one of the following environments:

### A. Windows Subsystem for Linux (WSL)

WSL provides a Linux environment directly integrated with Windows, offering a more robust and compatible environment for Python development, especially when dealing with libraries that have C extensions or complex dependencies.

#### Setup Steps (WSL - Ubuntu/Debian example):

1.  **Install WSL**: Follow Microsoft's official guide to install WSL and your preferred Linux distribution (e.g., Ubuntu).
    ```bash
    wsl --install
    ```
2.  **Update and Upgrade**: Once in your WSL terminal, update your package lists and upgrade installed packages.
    ```bash
    sudo apt update && sudo apt upgrade -y
    ```
3.  **Install Python**: Ensure Python 3.10+ is installed. WSL distributions usually come with Python, but you might need to install specific versions or `venv`.
    ```bash
    sudo apt install python3.10 python3.10-venv -y
    ```
4.  **Navigate to Project Directory**: Access your Windows project files from WSL. For example, if your project is at `C:\Users\YourUser\source\repos\New_UI`:
    ```bash
    cd /mnt/c/Users/YourUser/source/repos/New_UI
    ```
5.  **Create and Activate Virtual Environment**: It is crucial to use a virtual environment.
    ```bash
    python3.10 -m venv venv
    source venv/bin/activate
    ```
6.  **Install Dependencies**: Install project dependencies from `requirements.txt`.
    ```bash
    pip install -r requirements.txt
    ```

### B. Git Bash

Git Bash provides a Unix-like command-line experience on Windows, which can sometimes mitigate issues related to native Windows command prompt limitations or path handling.

#### Setup Steps (Git Bash):

1.  **Install Git for Windows**: Git Bash is included with Git for Windows. Download and install it from [git-scm.com](https://git-scm.com/download/win).
2.  **Ensure Python is in PATH**: Make sure your Python installation is accessible from Git Bash. You might need to add Python to your system's PATH environment variable during Python installation or manually.
3.  **Navigate to Project Directory**: Open Git Bash and navigate to your project directory.
    ```bash
    cd /c/Users/YourUser/source/repos/New_UI
    ```
4.  **Create and Activate Virtual Environment**: Use a virtual environment.
    ```bash
    python -m venv venv
    source venv/Scripts/activate
    ```
5.  **Install Dependencies**: Install project dependencies from `requirements.txt`.
    ```bash
    pip install -r requirements.txt
    ```

## 3. Running the Test Suite

Once the environment is set up and the virtual environment is activated, use the following command to run the full test suite:

```bash
python -m pytest --ignore=DELETED --ignore=Original_UnAltered
```

*   `python -m pytest`: Invokes pytest using the installed Python interpreter.
*   `--ignore=DELETED`: Excludes the `DELETED` directory, which contains deprecated or moved files that should not be part of the active test suite.
*   `--ignore=Original_UnAltered`: Excludes the `Original_UnAltered` directory, which contains a reference implementation and should not have its tests executed as part of the current project's suite.

## 4. Expected Outcome

In a correctly configured and stable environment, the test suite should execute without fatal exceptions. Individual test failures may still occur, which would then require further investigation and bug fixing within the application code. The primary goal of using these environments is to eliminate the `Windows fatal exception: access violation` crash.