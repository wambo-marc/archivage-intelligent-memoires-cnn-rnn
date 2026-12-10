[CmdletBinding()]
param(
    [ValidateRange(1, 50)]
    [int]$Epochs = 5,
    [switch]$IncludeSealedTest,
    [ValidateNotNullOrEmpty()]
    [string]$PythonExe = "python"
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot

Push-Location $ProjectRoot
try {
    $Steps = @(
        @{ Name = "Tests"; Args = @("-m", "pytest") },
        @{ Name = "Lint"; Args = @("-m", "ruff", "check", "archivage", "tests") },
        @{ Name = "Entraînement"; Args = @("-m", "archivage", "train", "--data", "data/synthetic", "--models", "models", "--epochs", "$Epochs") },
        @{ Name = "Évaluation des 100 pages"; Args = @("-m", "archivage", "evaluate", "--archive", "data/field_eval/sealed/field_eval_100.aes.zip", "--output", "outputs/evaluation-fields", "--models", "models") }
    )

    if ($IncludeSealedTest) {
        if ((Get-Date).Date -lt [datetime]"2026-12-18") {
            throw "Le test principal reste scellé jusqu'au 18 décembre 2026."
        }
        $Steps += @{ Name = "Évaluation du test principal"; Args = @("-m", "archivage", "evaluate", "--archive", "data/synthetic/sealed/test_set.aes.zip", "--output", "outputs/evaluation-main", "--models", "models") }
    }

    foreach ($Step in $Steps) {
        Write-Host "=== $($Step.Name) ==="
        $PythonArgs = $Step.Args
        & $PythonExe @PythonArgs
        if ($LASTEXITCODE -ne 0) {
            throw "Étape '$($Step.Name)' en échec (code $LASTEXITCODE)."
        }
    }

    Write-Host "Livrables mesurés :"
    Write-Host "  outputs/evaluation-main/metrics.json"
    Write-Host "  outputs/evaluation-main/catalogue.csv"
    Write-Host "  outputs/evaluation-main/audit_30_erreurs.csv"
    Write-Host "  outputs/evaluation-fields/metrics.json"
    Write-Host "  outputs/evaluation-fields/catalogue.csv"
    if ($IncludeSealedTest) {
        Write-Host "  outputs/evaluation-main/metrics.json"
        Write-Host "  outputs/evaluation-main/catalogue.csv"
        Write-Host "  outputs/evaluation-main/audit_30_erreurs.csv"
    }
}
finally {
    Pop-Location
}
