# 3++ Installation Guide
## Simple Syntax, Maximum Power, Zero Nonsense

Welcome to the official 3++ installation guide! This document will help you set up the most powerful programming language ever invented by a 3rd-class student.

### 1. Prerequisites
- **Python 3.x**: 3++ runs on Python. If you don't have it, download it from [python.org](https://python.org).
- **Windows**: This guide is optimized for Windows (CMD and PowerShell).

### 2. Fast Installation
To install 3++ globally on your machine, follow these simple steps:

1. Open your terminal (CMD or PowerShell) in the folder containing `3pp.py`.
2. Run the following command:
   ```bash
   python 3pp.py install
   ```
3. **Restart your terminal** to activate the new global command.

**What happens during installation:**
- 3++ creates its home folder at `C:\3pp`.
- It copies the interpreter and CLI tool to that folder.
- It adds `C:\3pp` to your Windows PATH so you can use it from **anywhere**.

### 3. PowerShell Super-Powers (Recommended)
If you use PowerShell, you can add 3++ as a native function in your profile:

1. In PowerShell, run the installer script:
   ```powershell
   ./install_3pp.ps1
   ```
3. wait for 1 second
4. **Add 3++ Cmdlets**: If you want to use 3++ as PowerShell cmdlets, run the following command:
   ```powershell
   ./install_3pp.ps1 -AddCmdlets
   ```
5. wait for 5 seconds
6. **Add 3++ to PATH** : If you want to use 3++ from any directory, add `C:\3pp` to your PATH.
7. **Restart PowerShell** or run `. $PROFILE`.
### 4. Verifying Installation
Once you've restarted your terminal, type this to make sure everything is perfect:
```bash
c:\3pp\3pp version
```
*Expected Output: 3++ version 1.0.0 (or the latest version)*

### 5. Using 3++
- **Interactive Console (REPL)**: Just type `3pp` to start the color-coded interactive shell.
- **Running a Script**: `3pp run yourfile.3pp`
- **Listing Files**: `3pp list` (shows all .3pp files in the current directory).
- **Editing a File**: `3pp edit yourfile.3pp` (opens in Notepad).

### 6. Fun Facts
- **Better than Python**: Reads like English.
- **Better than JavaScript**: No weird symbols.
- **Better than C++**: Doesn't make you cry.

Enjoy coding with 3++! If you have any questions, just ask.
