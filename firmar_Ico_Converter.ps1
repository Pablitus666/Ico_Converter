# firmar_ICO_Converter.ps1
$ErrorActionPreference = "Stop"

# ================= CONFIGURACIÓN =================

$certName      = "ICO_Converter_Dev"
$pfxPassword   = "Condorito123*#*?"   # ⚠️ Cambia esto si lo deseas
$exePath       = "C:\Users\GAMT\Desktop\Ico_Converter\dist\ICO_Converter.exe"

$pfxPath = "$PSScriptRoot\$certName.pfx"
$cerPath = "$PSScriptRoot\$certName.cer"

# ================= FUNCIONES =================

function Get-Signtool {
    Write-Host "🔎 Buscando signtool.exe..." -ForegroundColor Cyan
    $signtoolPath = $null

    $searchFolders = @(
        "C:\Program Files (x86)\Windows Kits\10\bin",
        "C:\Program Files\Windows Kits\10\bin",
        "C:\Program Files (x86)\Microsoft SDKs\Windows"
    )

    foreach ($folder in $searchFolders) {
        $found = Get-ChildItem -Path $folder -Filter signtool.exe -Recurse -ErrorAction SilentlyContinue |
                 Where-Object { $_.FullName -like "*\x64\*" } |
                 Sort-Object LastWriteTime -Descending |
                 Select-Object -First 1

        if ($found) {
            $signtoolPath = $found.FullName
            break
        }
    }

    if (-not $signtoolPath) {
        Write-Error "❌ No se encontró signtool.exe. Instala el Windows SDK."
        exit 1
    }

    Write-Host "✅ Signtool encontrado en: $signtoolPath" -ForegroundColor Green
    return $signtoolPath
}

# ================= LIMPIEZA =================

Write-Host "🧹 Eliminando certificados anteriores..." -ForegroundColor Cyan
Get-ChildItem Cert:\CurrentUser\My | Where-Object { $_.Subject -like "*CN=$certName*" } |
    Remove-Item -ErrorAction SilentlyContinue

Remove-Item $pfxPath, $cerPath -Force -ErrorAction SilentlyContinue

# ================= CREAR CERTIFICADO =================

Write-Host "📜 Creando certificado autofirmado..." -ForegroundColor Green
$cert = New-SelfSignedCertificate `
    -Type CodeSigningCert `
    -Subject "CN=Walter Pablo Téllez Ayala, O=ICO Converter, E=pharmakoz@gmail.com, C=BO" `
    -KeyAlgorithm RSA `
    -KeyLength 2048 `
    -HashAlgorithm SHA256 `
    -KeyExportPolicy Exportable `
    -CertStoreLocation "Cert:\CurrentUser\My" `
    -FriendlyName "ICO Converter – Code Signing Certificate" `
    -NotAfter (Get-Date).AddYears(5)

# ================= EXPORTAR =================

Write-Host "💾 Exportando certificados..." -ForegroundColor Green
$securePass = ConvertTo-SecureString $pfxPassword -AsPlainText -Force

Export-PfxCertificate -Cert $cert -FilePath $pfxPath -Password $securePass | Out-Null
Export-Certificate    -Cert $cert -FilePath $cerPath | Out-Null

# ================= INSTALAR EN ROOT =================

Write-Host "🔐 Instalando certificado en Root (usuario actual)..." -ForegroundColor Green
try {
    Import-Certificate -FilePath $cerPath -CertStoreLocation "Cert:\CurrentUser\Root" | Out-Null
} catch {
    Write-Warning "⚠️ No se pudo instalar en Root. Ejecuta PowerShell como administrador si deseas confianza total."
}

# ================= FIRMAR EXE =================

if (-not (Test-Path $exePath)) {
    Write-Error "❌ No se encontró el ejecutable: $exePath"
    exit 1
}

$signtool = Get-Signtool

Write-Host "🖊️ Firmando ICO_Converter.exe..." -ForegroundColor Yellow
& $signtool sign `
    /f $pfxPath `
    /p $pfxPassword `
    /fd SHA256 `
    /tr http://timestamp.digicert.com `
    /td SHA256 `
    "$exePath"

if ($LASTEXITCODE -ne 0) {
    Write-Error "❌ Error durante la firma. Código: $LASTEXITCODE"
    exit 1
}

Write-Host "✅ ICO_Converter.exe firmado correctamente." -ForegroundColor Green
Write-Host "🎉 Proceso finalizado con éxito." -ForegroundColor Green
