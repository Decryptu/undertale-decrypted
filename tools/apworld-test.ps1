# Generates seeds with the world inside an Archipelago 0.6.8 source checkout, with the world
# copied to worlds/undertale_beta and every other game removed (tools/prune_worlds.py).
#
#   pwsh tools/apworld-test.ps1                    # each YAML in tests/yamls solo, then all together
#   pwsh tools/apworld-test.ps1 -Only pacifist     # YAMLs whose file name contains "pacifist"
#   pwsh tools/apworld-test.ps1 -Yaml my.yaml      # one extra YAML (for example a site export)
#   pwsh tools/apworld-test.ps1 -Tests             # also run Archipelago's generic world tests
#
# The first run clones Archipelago and installs its Python packages into a virtualenv
# (Python 3.12, from the py launcher) under %LOCALAPPDATA%\undertale-decrypted\archipelago.
# -Reinstall starts that over. Spoilers and seeds go to a temporary folder that is deleted.
param(
    [switch]$Reinstall,
    [switch]$Tests,
    [string]$Only = "",
    [string[]]$Yaml = @(),
    [int]$Seed = 12345
)
$ErrorActionPreference = "Stop"
$env:PIP_DISABLE_PIP_VERSION_CHECK = "1"
$apRef = "54803be064fc7e80c4628777ed0b46a9390f255f"   # Archipelago 0.6.8, as in .github/workflows/apworld.yml
$repo = (git rev-parse --show-toplevel).Trim()
$ap = Join-Path $env:LOCALAPPDATA "undertale-decrypted\archipelago"
$python = Join-Path $ap ".venv\Scripts\python.exe"
$marker = Join-Path $ap ".utd-ready"

function Run([string]$exe, [string[]]$argv) {
    & $exe @argv
    if ($LASTEXITCODE) { throw "$exe $($argv -join ' ') failed ($LASTEXITCODE)" }
}

if ($Reinstall -and (Test-Path $ap)) { Remove-Item -Recurse -Force $ap }
if (-not (Test-Path $marker) -or (Get-Content $marker) -ne $apRef) {
    if (Test-Path $ap) { Remove-Item -Recurse -Force $ap }
    New-Item -ItemType Directory -Force $ap | Out-Null
    Run git @("-C", $ap, "init", "-q")
    Run git @("-C", $ap, "fetch", "-q", "--depth", "1", "https://github.com/ArchipelagoMW/Archipelago.git", $apRef)
    Run git @("-C", $ap, "-c", "advice.detachedHead=false", "checkout", "-q", "FETCH_HEAD")
    Run py @("-3.12", "-m", "venv", (Join-Path $ap ".venv"))
    Push-Location $ap
    try {
        Run $python @("-m", "pip", "install", "-q", "--upgrade", "pip")
        Run $python @("-m", "pip", "install", "-q", "-r", "ci-requirements.txt")
        Run $python @("ModuleUpdate.py", "--yes", "--force")
        $env:SKIP_REQUIREMENTS_UPDATE = "1"
        Run $python @("Launcher.py", "--update_settings")
    } finally { Pop-Location }
    Set-Content -LiteralPath $marker -Value $apRef -NoNewline
}

$world = Join-Path $ap "worlds\undertale_beta"
Run $python @((Join-Path $repo "tools\build_apworld.py"), "--dir", $world)
Run $python @((Join-Path $repo "tools\prune_worlds.py"), $ap)

$cases = @(Get-ChildItem (Join-Path $repo "tests\yamls") -Filter *.yaml | Where-Object { $_.BaseName -like "*$Only*" })
$cases += $Yaml | ForEach-Object { Get-Item $_ }
if (-not $cases) { throw "No YAML matches '$Only'" }

$tmp = Join-Path ([IO.Path]::GetTempPath()) ("utd-gen-" + [Guid]::NewGuid().ToString("N").Substring(0, 8))
$failed = @()
$env:SKIP_REQUIREMENTS_UPDATE = "1"
Push-Location $ap
try {
    $runs = @($cases | ForEach-Object { ,@($_.BaseName, @($_)) })
    if ($cases.Count -gt 1) { $runs += ,@("multiworld", $cases) }
    foreach ($run in $runs) {
        $name, $files = $run
        $players = Join-Path $tmp "$name\players"
        $output = Join-Path $tmp "$name\output"
        New-Item -ItemType Directory -Force $players, $output | Out-Null
        $i = 0
        foreach ($file in $files) {
            # Give every slot a distinct name so the multiworld run accepts copies of one YAML.
            $i++
            $slot = "P$i" + ($file.BaseName -replace '[^A-Za-z0-9]', '')
            if ($slot.Length -gt 16) { $slot = $slot.Substring(0, 16) }
            (Get-Content -Raw $file.FullName) -replace '(?m)^name:.*$', "name: $slot" |
                Set-Content -LiteralPath (Join-Path $players "$i-$($file.Name)") -NoNewline
        }
        $sw = [Diagnostics.Stopwatch]::StartNew()
        & $python Generate.py --player_files_path $players --outputpath $output --seed $Seed --spoiler 1 *> (Join-Path $tmp "$name.log")
        $code = $LASTEXITCODE
        $zip = Get-ChildItem $output -Filter "AP_*.zip" -ErrorAction SilentlyContinue
        if ($code -or -not $zip) {
            $failed += $name
            Write-Host "FAIL $name ($([int]$sw.Elapsed.TotalSeconds) s)" -ForegroundColor Red
            Get-Content (Join-Path $tmp "$name.log") -Tail 25 | ForEach-Object { Write-Host "  $_" }
        } else {
            Write-Host "ok   $name ($([int]$sw.Elapsed.TotalSeconds) s, $($files.Count) slot(s))"
        }
    }
    if ($Tests) {
        & $python -m pytest worlds/undertale_beta/test test/general -q -x -p no:cacheprovider
        if ($LASTEXITCODE) { $failed += "world/generic tests" }
    }
} finally {
    Pop-Location
    if (Test-Path $tmp) { Remove-Item -Recurse -Force $tmp }
}
if ($failed) { throw "Failed: $($failed -join ', ')" }
Write-Host "All generation cases passed."
