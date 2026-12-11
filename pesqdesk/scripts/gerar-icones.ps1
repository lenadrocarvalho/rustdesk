<#
.SYNOPSIS
  Gera todos os ícones e logotipos do PesqDesk a partir da logomarca da Pesqueira Contabilidade.

.DESCRIPTION
  Entrada : pesqdesk/marca/original/logo-pesqueira-original.png (círculo bordô com "Q" branco, fundo branco)
  Saída   : pesqdesk/marca/gerados/*  (PNG, ICO e SVG usados pelo script aplicar_marca.py)

  A logomarca NÃO é redesenhada: o script apenas recorta o círculo, torna transparente o fundo
  branco que fica FORA do círculo e redimensiona. Proporções, cores e elementos são preservados.

  Para trocar a logomarca no futuro (ex.: arquivo em maior resolução), substitua o PNG em
  marca/original mantendo o nome — ou passe -Origem — e rode novamente:
      powershell -ExecutionPolicy Bypass -File pesqdesk\scripts\gerar-icones.ps1
#>
param(
    [string]$Origem = (Join-Path $PSScriptRoot '..\marca\original\logo-pesqueira-original.png'),
    [string]$Destino = (Join-Path $PSScriptRoot '..\marca\gerados')
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

# Cores da identidade visual (amostradas da logomarca original)
$CorBordo = [System.Drawing.Color]::FromArgb(255, 0x70, 0x1D, 0x2F)   # #701D2F
$CorTextoSecundario = [System.Drawing.Color]::FromArgb(255, 0x5F, 0x5F, 0x5F)

$Origem = (Resolve-Path $Origem).Path
New-Item -ItemType Directory -Force $Destino | Out-Null
$Destino = (Resolve-Path $Destino).Path

# ---------------------------------------------------------------------------
# 1. Recorta o círculo da logomarca e torna transparente o fundo externo
# ---------------------------------------------------------------------------
$src = New-Object System.Drawing.Bitmap $Origem
try {
    # Caixa delimitadora dos pixels "escuros" (o círculo bordô)
    $minX = $src.Width; $minY = $src.Height; $maxX = -1; $maxY = -1
    for ($y = 0; $y -lt $src.Height; $y++) {
        for ($x = 0; $x -lt $src.Width; $x++) {
            $c = $src.GetPixel($x, $y)
            if ($c.R -lt 200 -and $c.G -lt 160 -and $c.B -lt 170) {
                if ($x -lt $minX) { $minX = $x }; if ($x -gt $maxX) { $maxX = $x }
                if ($y -lt $minY) { $minY = $y }; if ($y -gt $maxY) { $maxY = $y }
            }
        }
    }
    if ($maxX -lt 0) { throw "Não foi possível localizar o círculo da logomarca em $Origem" }

    $cx = ($minX + $maxX + 1) / 2.0
    $cy = ($minY + $maxY + 1) / 2.0
    $r = [Math]::Max($maxX - $minX + 1, $maxY - $minY + 1) / 2.0
    $lado = [int][Math]::Ceiling(2 * $r)
    $x0 = $cx - $lado / 2.0; $y0 = $cy - $lado / 2.0
    Write-Host ("Círculo detectado: centro=({0:N1},{1:N1}) raio={2:N1}px" -f $cx, $cy, $r)

    $base = New-Object System.Drawing.Bitmap $lado, $lado, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    for ($y = 0; $y -lt $lado; $y++) {
        for ($x = 0; $x -lt $lado; $x++) {
            $sx = [int][Math]::Floor($x0 + $x); $sy = [int][Math]::Floor($y0 + $y)
            $d = [Math]::Sqrt([Math]::Pow($x0 + $x + 0.5 - $cx, 2) + [Math]::Pow($y0 + $y + 0.5 - $cy, 2))
            $alfa = [Math]::Max(0.0, [Math]::Min(1.0, $r - $d + 0.5))
            if ($alfa -le 0 -or $sx -lt 0 -or $sy -lt 0 -or $sx -ge $src.Width -or $sy -ge $src.Height) {
                $base.SetPixel($x, $y, [System.Drawing.Color]::Transparent); continue
            }
            # Na borda antisserrilhada a captura mistura bordô com o fundo branco;
            # ali usamos a cor do próprio círculo para não deixar halo branco.
            $c = if ($d -gt $r - 1.5) { $CorBordo } else { $src.GetPixel($sx, $sy) }
            $base.SetPixel($x, $y, [System.Drawing.Color]::FromArgb([int](255 * $alfa), $c.R, $c.G, $c.B))
        }
    }
}
finally { $src.Dispose() }

function Novo-Redimensionado([System.Drawing.Bitmap]$img, [int]$tam) {
    $bmp = New-Object System.Drawing.Bitmap $tam, $tam, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::HighQuality
    $g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
    $g.CompositingQuality = [System.Drawing.Drawing2D.CompositingQuality]::HighQuality
    $attr = New-Object System.Drawing.Imaging.ImageAttributes
    $attr.SetWrapMode([System.Drawing.Drawing2D.WrapMode]::TileFlipXY)   # evita borda escura no redimensionamento
    $g.DrawImage($img, (New-Object System.Drawing.Rectangle 0, 0, $tam, $tam), 0, 0, $img.Width, $img.Height, [System.Drawing.GraphicsUnit]::Pixel, $attr)
    $g.Dispose()
    return $bmp
}

function Get-PngBytes([System.Drawing.Bitmap]$bmp) {
    $ms = New-Object System.IO.MemoryStream
    $bmp.Save($ms, [System.Drawing.Imaging.ImageFormat]::Png)
    $bytes = $ms.ToArray(); $ms.Dispose(); return , $bytes
}

# ICO com quadros PNG (formato aceito pelo Windows Vista em diante, inclusive no Windows 10/11)
function Save-Ico([System.Drawing.Bitmap]$img, [int[]]$tamanhos, [string]$caminho) {
    $quadros = foreach ($t in $tamanhos) { $b = Novo-Redimensionado $img $t; , (Get-PngBytes $b); $b.Dispose() }
    $fs = [System.IO.File]::Create($caminho); $w = New-Object System.IO.BinaryWriter $fs
    $w.Write([uint16]0); $w.Write([uint16]1); $w.Write([uint16]$tamanhos.Count)
    $offset = 6 + 16 * $tamanhos.Count
    for ($i = 0; $i -lt $tamanhos.Count; $i++) {
        $t = $tamanhos[$i]; $dim = if ($t -ge 256) { 0 } else { $t }
        $w.Write([byte]$dim); $w.Write([byte]$dim); $w.Write([byte]0); $w.Write([byte]0)
        $w.Write([uint16]1); $w.Write([uint16]32)
        $w.Write([uint32]$quadros[$i].Length); $w.Write([uint32]$offset)
        $offset += $quadros[$i].Length
    }
    foreach ($q in $quadros) { $w.Write($q) }
    $w.Dispose(); $fs.Dispose()
}

function Save-Png([System.Drawing.Bitmap]$img, [int]$tam, [string]$nome) {
    $b = Novo-Redimensionado $img $tam
    $b.Save((Join-Path $Destino $nome), [System.Drawing.Imaging.ImageFormat]::Png); $b.Dispose()
}

# ---------------------------------------------------------------------------
# 2. Ícones
# ---------------------------------------------------------------------------
foreach ($t in 16, 32, 48, 64, 128, 256) { Save-Png $base $t "icone-$t.png" }
Save-Ico $base @(16, 20, 24, 32, 40, 48, 64, 128, 256) (Join-Path $Destino 'icone.ico')        # programa, atalhos, instalador
Save-Ico $base @(16, 20, 24, 32, 48, 64) (Join-Path $Destino 'icone-bandeja.ico')               # área de notificação

# SVG com a imagem embutida (usado só como alternativa quando assets/icon.png não carrega)
$b64 = [Convert]::ToBase64String((Get-PngBytes (Novo-Redimensionado $base 256)))
@"
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="256" height="256" viewBox="0 0 256 256">
  <title>PesqDesk - Pesqueira Contabilidade</title>
  <image width="256" height="256" xlink:href="data:image/png;base64,$b64"/>
</svg>
"@ | Set-Content -Encoding UTF8 (Join-Path $Destino 'icone.svg')

# ---------------------------------------------------------------------------
# 3. Logotipo do cabeçalho da janela (máx. 300x60 na tela; gerado em 2x para telas de alta densidade)
# ---------------------------------------------------------------------------
function Save-Logotipo([System.Drawing.Color]$corNome, [System.Drawing.Color]$corDescricao, [string]$nome) {
    $W = 600; $H = 120
    $bmp = New-Object System.Drawing.Bitmap $W, $H, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = 'HighQuality'; $g.InterpolationMode = 'HighQualityBicubic'
    $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    $icone = Novo-Redimensionado $base 112
    $g.DrawImage($icone, 4, 4, 112, 112); $icone.Dispose()
    $fNome = New-Object System.Drawing.Font 'Segoe UI', 46, ([System.Drawing.FontStyle]::Bold), ([System.Drawing.GraphicsUnit]::Pixel)
    $fDesc = New-Object System.Drawing.Font 'Segoe UI', 20,([System.Drawing.FontStyle]::Regular), ([System.Drawing.GraphicsUnit]::Pixel)
    $g.DrawString('PesqDesk', $fNome, (New-Object System.Drawing.SolidBrush $corNome), 132, 10)
    $g.DrawString('Acesso Remoto  ·  Pesqueira Contabilidade', $fDesc, (New-Object System.Drawing.SolidBrush $corDescricao), 136, 72)
    $g.Dispose()
    $bmp.Save((Join-Path $Destino $nome), [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
}
Save-Logotipo $CorBordo $CorTextoSecundario 'logotipo.png'
Save-Logotipo ([System.Drawing.Color]::White) ([System.Drawing.Color]::FromArgb(255, 0xC8, 0xC8, 0xC8)) 'logotipo-escuro.png'

$base.Dispose()
Get-ChildItem $Destino | Select-Object Name, Length | Format-Table -AutoSize
