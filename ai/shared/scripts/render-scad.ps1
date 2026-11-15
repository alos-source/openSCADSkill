param(
    [Parameter(Mandatory = $true)]
    [string]$InputFile,

    [string]$OutputFile,

    [string]$Size = "800x600",

    [int]$Iteration = 0,

    [string]$Part,

    [switch]$Render,

    [switch]$MultiView,

    [switch]$Highlight
)

$ErrorActionPreference = "Stop"

$cliArgs = @("render", $InputFile, "--size", $Size)
if ($OutputFile) { $cliArgs += @("--output", $OutputFile) }
if ($Iteration -gt 0) { $cliArgs += @("--iteration", "$Iteration") }
if ($Part) { $cliArgs += @("--part", $Part) }
if ($Render) { $cliArgs += "--render" }
if ($MultiView) { $cliArgs += "--multiview" }
if ($Highlight) { $cliArgs += "--highlight" }

$invoker = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) "invoke-scad-cli.ps1"
& $invoker -CliArgs $cliArgs
exit $LASTEXITCODE
