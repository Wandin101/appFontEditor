#!/usr/bin/env python3
"""
Fase 4 - Cria glifos vetoriais ACHATADOS (flattened) com acentos maiores e centralizados.
Uso: python corrige_fonte_avancado.py <arquivo_json>
"""

import sys
import json
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen

# ============================================================
# 1. DEFINIÇÃO DOS CARACTERES PRIORITÁRIOS COM OFFSETS MANUAIS
# ============================================================
PRIORITARIOS = {
    # minúsculos: (base, acento, offset_x, offset_y)
    0x00E7: ('c', 'cedilha', 80, -120),   # ç
    0x00E3: ('a', 'tilde',   100, 750),   # ã
    0x00F5: ('o', 'tilde',   100, 750),   # õ
    0x00E1: ('a', 'acute',   100, 750),   # á
    0x00E9: ('e', 'acute',   100, 750),   # é
    0x00E2: ('a', 'circumflex', 300, 700),  # â 
    0x00EA: ('e', 'circumflex', 300, 700),  # ê 
    0x00F4: ('o', 'circumflex', 300, 700),  # ô 
    # maiúsculos
    0x00C7: ('C', 'cedilha', 120, -120),  # Ç
    0x00C3: ('A', 'tilde',   150, 800),   # Ã
    0x00D5: ('O', 'tilde',   150, 800),   # Õ
    0x00C1: ('A', 'acute',   150, 800),   # Á
    0x00C9: ('E', 'acute',   150, 800),
    0x00C2: ('A', 'circumflex', 360, 820),  # Â 
    0x00CA: ('E', 'circumflex', 360, 820),  # Ê 
    0x00D4: ('O', 'circumflex', 360, 820),  # Ô 
}

# ============================================================
# 2. FUNÇÕES PARA CRIAR GLIFOS DE ACENTO (MAIORES E CENTRALIZADOS)
# ============================================================
def criar_glifo_acute(units_per_em):
    """Glifo de acento agudo (triângulo) maior - largura ~400, altura ~500"""
    largura = units_per_em // 2   # ~510 (antes era /4)
    altura = units_per_em // 2    # ~510
    g = Glyph()
    pen = TTGlyphPen(None)
    # Desenha um triângulo mais grosso
    pen.moveTo((0, 0))
    pen.lineTo((largura, altura))
    pen.lineTo((largura * 2, 0))
    pen.closePath()
    g = pen.glyph()
    g.width = largura * 2
    return g

def criar_glifo_tilde(units_per_em):
    """Glifo de til (curva) maior - largura ~500, altura ~120"""
    largura = units_per_em // 2   # ~510 (antes /3)
    altura = units_per_em // 8    # ~127
    g = Glyph()
    pen = TTGlyphPen(None)
    # Desenha um arco mais largo
    pen.moveTo((0, altura))
    pen.curveTo((largura//3, altura*2), (largura*2//3, 0), (largura, altura))
    pen.lineTo((largura, altura))
    pen.closePath()
    g = pen.glyph()
    g.width = largura
    return g

def criar_glifo_cedilha(units_per_em):
    """Glifo de cedilha (vírgula) maior - largura ~300, altura ~100"""
    largura = units_per_em // 3   # ~340 (antes /5)
    altura = units_per_em // 10   # ~102
    g = Glyph()
    pen = TTGlyphPen(None)
    pen.moveTo((0, 0))
    pen.curveTo((largura//2, -altura), (largura, -altura//2), (largura, 0))
    pen.lineTo((0, 0))
    pen.closePath()
    g = pen.glyph()
    g.width = largura
    return g

def garantir_glifo_acento(font, nome_acento, units_per_em):
    if nome_acento in font['glyf']:
        print(f"   ✅ Glifo '{nome_acento}' já existe.")
        return True
    if nome_acento == 'acute':
        novo = criar_glifo_acute(units_per_em)
    elif nome_acento == 'tilde':
        novo = criar_glifo_tilde(units_per_em)
    elif nome_acento == 'cedilha':
        novo = criar_glifo_cedilha(units_per_em)
    elif nome_acento == 'circumflex':
        novo = criar_glifo_circumflex(units_per_em)
    else:
        print(f"   ⚠️  Acento '{nome_acento}' não suportado.")
        return False
    font['glyf'][nome_acento] = novo
    font['hmtx'][nome_acento] = (novo.width, 0)
    if nome_acento not in font.getGlyphOrder():
        font.setGlyphOrder(font.getGlyphOrder() + [nome_acento])
    print(f"   🆕 Glifo '{nome_acento}' criado. Largura={novo.width}")
    return True
# ============================================================
# 3. FUNÇÃO PARA ADICIONAR GLIFO ACHATADO (COM OFFSET X E Y)
# ============================================================


def criar_glifo_circumflex(units_per_em):
    largura = units_per_em // 2
    altura = units_per_em // 7

    pen = TTGlyphPen(None)

    # formato mais "chapado" e grosso, menos pirâmide
    pen.moveTo((0, 0))
    pen.lineTo((largura * 0.18, altura * 0.55))
    pen.lineTo((largura * 0.34, altura * 0.95))
    pen.lineTo((largura * 0.50, altura * 1.00))
    pen.lineTo((largura * 0.66, altura * 0.95))
    pen.lineTo((largura * 0.82, altura * 0.55))
    pen.lineTo((largura, 0))
    pen.lineTo((largura * 0.82, 0))
    pen.lineTo((largura * 0.50, altura * 0.55))
    pen.lineTo((largura * 0.18, 0))
    pen.closePath()

    g = pen.glyph()
    g.width = int(largura)
    return g

def adicionar_glifo_achatado(font, unicode_char, base_glyph, acento_glyph, offset_x, offset_y):
    glyph_name = f"uni{unicode_char:04X}"

    if base_glyph not in font['glyf'] or acento_glyph not in font['glyf']:
        return False, "Base ou acento não encontrado"

    base = font['glyf'][base_glyph]
    acento = font['glyf'][acento_glyph]

    base_width, _ = font['hmtx'][base_glyph]
    accent_width, _ = font['hmtx'][acento_glyph]

    # =========================
    # 🔥 AJUSTE INTELIGENTE SÓ PRO ^
    # =========================
    scale_x = 1.0
    scale_y = 1.0

    if acento_glyph == "circumflex":
        scale_x = base_width / accent_width * 0.68
        scale_y = scale_x * 0.50

        offset_x = (base_width - (accent_width * scale_x)) / 2

        y_top = 0
        if hasattr(base, 'coordinates') and base.coordinates:
            y_top = max(p[1] for p in base.coordinates)

        if base_glyph == "A":
            offset_y = y_top + (font['head'].unitsPerEm * 0.01)
        else:
            offset_y = y_top + (font['head'].unitsPerEm * 0.04)

    # =========================

    recorder = RecordingPen()

    # desenha base
    base.draw(recorder, font['glyf'])

    # aplica escala + posição no acento
    transform_pen = TransformPen(
        recorder,
        (scale_x, 0, 0, scale_y, offset_x, offset_y)
    )

    acento.draw(transform_pen, font['glyf'])

    tt_pen = TTGlyphPen(font.getGlyphSet())
    recorder.replay(tt_pen)
    new_glyph = tt_pen.glyph()

    new_glyph.width = base_width

    font['glyf'][glyph_name] = new_glyph
    font['hmtx'][glyph_name] = (base_width, 0)

    if glyph_name not in font.getGlyphOrder():
        font.setGlyphOrder(font.getGlyphOrder() + [glyph_name])

    font.getBestCmap()[unicode_char] = glyph_name

    pontos = 0
    if hasattr(new_glyph, 'coordinates') and new_glyph.coordinates:
        pontos = len(new_glyph.coordinates)

    return True, pontos

# ============================================================
# 4. FUNÇÃO PRINCIPAL
# ============================================================
def main():
    if len(sys.argv) < 2:
        print("Uso: python corrige_fonte_avancado.py <arquivo_json>")
        sys.exit(1)
    
    with open(sys.argv[1], 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    fonte_original = data['fonte_original']
    fonte_saida = data['fonte_saida']
    chars_hex = data['caracteres_ausentes']
    caracteres_ausentes = [int(h, 16) for h in chars_hex]
    
    # Filtrar apenas os prioritários
    caracteres_a_corrigir = [ch for ch in caracteres_ausentes if ch in PRIORITARIOS]
    if not caracteres_a_corrigir:
        print("Nenhum caractere prioritário ausente. Nada a fazer.")
        return
    
    print(f"\n📁 Fonte original: {fonte_original}")
    print(f"💾 Fonte de saída: {fonte_saida}")
    print(f"🔧 Corrigindo {len(caracteres_a_corrigir)} caracteres prioritários via glifos achatados.")
    
    font = TTFont(fonte_original)
    upem = font['head'].unitsPerEm
    print(f"   Units per Em: {upem}")
    
    # Garantir que os glifos de acento existam
    acentos_necessarios = set()
    for ch in caracteres_a_corrigir:
        base, acento, _, _ = PRIORITARIOS[ch]
        acentos_necessarios.add(acento)
    for acento in acentos_necessarios:
        garantir_glifo_acento(font, acento, upem)
    
    # Adicionar glifos achatados
    adicionados = 0
    for ch in caracteres_a_corrigir:
        base, acento, off_x, off_y = PRIORITARIOS[ch]
        ch_str = chr(ch) if ch > 0x20 else f"U+{ch:04X}"
        ok, pontos = adicionar_glifo_achatado(font, ch, base, acento, off_x, off_y)
        if ok:
            print(f"   ✅ {ch_str} (U+{ch:04X}) = {base} + {acento} (offset_x={off_x}, offset_y={off_y}) | pontos={pontos}")
            adicionados += 1
        else:
            print(f"   ❌ Falha ao adicionar {ch_str}: {pontos}")
    
    if adicionados == 0:
        print("Nenhum glifo adicionado. Fonte não será salva.")
        font.close()
        return
    
    # Recalcular número de glifos
    font['maxp'].numGlyphs = len(font.getGlyphOrder())
    
    print(f"\n💾 Salvando fonte com {adicionados} glifos achatados...")
    font.save(fonte_saida)
    font.close()
    print(f"✅ Fonte salva em: {fonte_saida}")

if __name__ == "__main__":
    main()