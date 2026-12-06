# Copies Undertale's save folders into local/saves/<timestamp>/ and never writes to them.
#   %LOCALAPPDATA%\UNDERTALE     vanilla saves (file0, file9, undertale.ini, config.ini)
#   %LOCALAPPDATA%\UNDERTALEAP   saves and client exchange files of the patched game
$ErrorActionPreference = "Stop"
$repo = (git rev-parse --show-toplevel).Trim()
$target = Join-Path $repo ("local\saves\" + (Get-Date -Format "yyyyMMdd-HHmmss"))
$copied = 0
foreach ($name in "UNDERTALE", "UNDERTALEAP") {
    $source = Join-Path $env:LOCALAPPDATA $name
    if (Test-Path $source) {
        New-Item -ItemType Directory -Force $target | Out-Null
        Copy-Item -Recurse $source (Join-Path $target $name)
        $copied++
    }
}
if ($copied) { Write-Host "Backed up $copied save folder(s) to $target" } else { Write-Host "No Undertale save folders found" }
