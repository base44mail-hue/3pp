$scriptPath = "C:\Users\User\Downloads\3++\3pp.py"
$pythonExe = "C:\Users\User\AppData\Local\Microsoft\WindowsApps\PythonSoftwareFoundation.Python.3.13_qbz5n2kfra8p0\python.exe"
function 3pp { & $pythonExe $scriptPath $args }
function 3pp-console { & $pythonExe $scriptPath console }
Export-ModuleMember -Function 3pp, 3pp-console