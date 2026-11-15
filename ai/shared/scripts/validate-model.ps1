param(
    [Parameter(Mandatory = $true)]
    [string]$InputFile,

    [string]$Part
)

$ErrorActionPreference = "Stop"

$cliArgs = @("validate", $InputFile)
if ($Part) { $cliArgs += @("--part", $Part) }

$invoker = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) "invoke-scad-cli.ps1"
& $invoker -CliArgs $cliArgs
exit $LASTEXITCODE
