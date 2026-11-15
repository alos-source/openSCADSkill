param(
    [Parameter(Mandatory = $true)]
    [string]$InputFile,

    [string]$OutputFile,

    [string]$Part,

    [switch]$NoAutoPart
)

$ErrorActionPreference = "Stop"

$cliArgs = @("export", $InputFile)
if ($OutputFile) { $cliArgs += @("--output", $OutputFile) }
if ($Part) { $cliArgs += @("--part", $Part) }
if ($NoAutoPart) { $cliArgs += "--no-auto-part" }

$invoker = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) "invoke-scad-cli.ps1"
& $invoker -CliArgs $cliArgs
exit $LASTEXITCODE
