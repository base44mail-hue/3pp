# 3++ PowerShell Module
# Provides cmdlets for the 3++ programming language.

$3ppPy = Join-Path "C:\3pp" "3pp.py"
$pythonExe = (Get-Command python -ErrorAction SilentlyContinue).Source

function Invoke-3pp {
    <#
    .SYNOPSIS
        Führt ein 3++ Programm aus.
    .EXAMPLE
        Invoke-3pp -File "welcome.3pp"
    .EXAMPLE
        Invoke-3pp -File "demo.3pp" -Function "greet"
    #>
    [CmdletBinding()]
    param(
        [Parameter(Mandatory=$true, Position=0)]
        [string]$File,

        [Parameter(Position=1)]
        [string]$Function
    )

    if (-not (Test-Path $File)) {
        Write-Error "3++ noticed a small bug: File '$File' not found."
        return
    }

    if ($Function) {
        & "$pythonExe" "$3ppPy" "run" "$File" "$Function"
    } else {
        & "$pythonExe" "$3ppPy" "run" "$File"
    }
}

function Start-3ppConsole {
    <#
    .SYNOPSIS
        Startet die interaktive 3++ Konsole.
    #>
    [CmdletBinding()]
    param()
    & "$pythonExe" "$3ppPy" "console"
}

function Get-3ppVersion {
    <#
    .SYNOPSIS
        Gibt die aktuelle Version von 3++ aus.
    #>
    [CmdletBinding()]
    param()
    & "$pythonExe" "$3ppPy" "version"
}

function Get-3ppFiles {
    <#
    .SYNOPSIS
        Listet alle .3pp Dateien im aktuellen Verzeichnis auf.
    #>
    [CmdletBinding()]
    param()
    & "$pythonExe" "$3ppPy" "list"
}

# Aliase für einfachere Bedienung
Set-Alias -Name 3pp -Value Invoke-3pp
Set-Alias -Name 3ppc -Value Start-3ppConsole

Export-ModuleMember -Function Invoke-3pp, Start-3ppConsole, Get-3ppVersion, Get-3ppFiles -Alias 3pp, 3ppc
