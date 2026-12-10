# kodkalitesi canlı demo. Kullanım: powershell -ExecutionPolicy Bypass -File .\demo.ps1 [-NoPause] [-NoOpen]
param([switch]$NoPause, [switch]$NoOpen)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONIOENCODING = 'utf-8'

# Python 3.12+ kontrolü
$surum = $null
if (Get-Command python -ErrorAction SilentlyContinue) { $surum = (& python -c "import sys; print('%d.%d' % sys.version_info[:2])") }
if (-not $surum -or [version]$surum -lt [version]'3.12') {
    Write-Host "HATA: Python 3.12 veya daha yeni bir sürüm gerekli (bulunan: $surum)." -ForegroundColor Red
    exit 1
}

function Adim($baslik, $komut) {
    Write-Host "`n=== $baslik ===" -ForegroundColor Cyan
    if ($komut) {
        Write-Host "> $komut" -ForegroundColor Yellow
        Invoke-Expression $komut
        if ($LASTEXITCODE -ne 0) {
            Write-Host "HATA: '$baslik' adımı başarısız (çıkış kodu $LASTEXITCODE). Demo durduruldu." -ForegroundColor Red
            exit 1
        }
    }
}
function Goster($yol) {
    if (-not (Test-Path $yol)) {
        Write-Host "HATA: Dosya bulunamadı: $yol" -ForegroundColor Red
        exit 1
    }
    if ($NoOpen) { Write-Host "(-NoOpen) Açılmadı: $yol" } else { Start-Process (Resolve-Path $yol).Path }
}
function Bekle { if (-not $NoPause) { Read-Host "Devam etmek için Enter" | Out-Null } }

Adim "1) Canlı tarama" "python -m kodkalitesi scan ./kodkalitesi --out artifacts/demo/tarama"
Goster "artifacts/demo/tarama/scan.html"
Bekle

$e = "experiments/evidence/suntech-cati-radari"
Adim "2) Refaktör karşılaştırması" "python -m kodkalitesi compare $e/once/scan.json $e/sonra/scan.json --out artifacts/demo/fark"
Goster "artifacts/demo/fark/comparison.html"
Write-Host "İPUCU: Sayfada 'uygunluk_skoru_hesapla' fonksiyonunu arayın: dallanma puanı 6 -> 5." -ForegroundColor Green
Bekle

Adim "3) Test önceliği (hazır çıktı, komut yok)" $null
Goster "experiments/evidence/study/suntech-cati-radari/priority.html"
Write-Host "`nDemo tamamlandı." -ForegroundColor Green
