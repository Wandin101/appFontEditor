
$freetype_include = "C:/msys64/ucrt64/include/freetype2"
$freetype_lib = "C:/msys64/ucrt64/lib"

Write-Host "Compilando detecta_fonte.c ..." -ForegroundColor Cyan
gcc detecta_fonte.c -o detecta_fonte -I"$freetype_include" -L"$freetype_lib" -lfreetype -ljson-c

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Compilação bem-sucedida! Execute ./detecta_fonte.exe" -ForegroundColor Green
} else {
    Write-Host "❌ Erro na compilação." -ForegroundColor Red
}