param(
    [Parameter(Mandatory = $true)]
    [string[]]$CliArgs
)

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$repoRoot = (Resolve-Path (Join-Path $scriptDir "..\..\..")).Path
$cliScript = Join-Path $scriptDir "scad_cli.py"

$uv = Get-Command uv -ErrorAction SilentlyContinue
if ($uv) {
    & $uv.Source --project $repoRoot run python $cliScript @CliArgs
    exit $LASTEXITCODE
}

foreach ($pyName in @("python3", "python")) {
    $py = Get-Command $pyName -ErrorAction SilentlyContinue
    if ($py) {
        & $py.Source $cliScript @CliArgs
        exit $LASTEXITCODE
    }
}

throw "Neither 'uv' nor 'python' was found on PATH."
