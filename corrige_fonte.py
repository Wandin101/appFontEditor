import sys
import json
import copy
from fontTools.ttLib import TTFont

def main():
    if len(sys.argv) < 2:
        print("Uso: python corrige_fonte.py <json>")
        sys.exit(1)

    json_path = sys.argv[1]
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    fonte_original = data['fonte_original']
    fonte_saida = data['fonte_saida']
    chars_hex = data['caracteres_ausentes']
    caracteres = [int(h, 16) for h in chars_hex]

    print(f"Abrindo fonte: {fonte_original}")
    font = TTFont(fonte_original)

    # Caractere base (a)
    GLYPH_BASE = ord('a')
    cmap = font.getBestCmap()
    if GLYPH_BASE not in cmap:
        print(f"Erro: Caractere base 'a' não encontrado.")
        sys.exit(1)

    glyph_base_name = cmap[GLYPH_BASE]
    print(f"Glyph base: '{glyph_base_name}'")

    # Referências internas
    glyf_table = font['glyf']          # tabela de contornos
    hmtx_table = font['hmtx']          # métricas horizontais
    maxp_table = font['maxp']          # cabeçalho com numGlyphs
    cmap_tables = font['cmap'].tables  # lista de subtabelas cmap

    # Para cada caractere ausente...
    for ch in caracteres:
        new_name = f"uni{ch:04X}"

        # Evita duplicação
        if new_name in glyf_table.glyphOrder:
            print(f"⚠️  {new_name} já existe. Ignorando.")
            continue

        # 1. Copia o glyph base (deep copy)
        glyf_table.glyphs[new_name] = copy.deepcopy(glyf_table.glyphs[glyph_base_name])

        # 2. Adiciona o nome na ordem dos glyphs da tabela glyf
        glyf_table.glyphOrder.append(new_name)

        # 3. Copia as métricas horizontais (largura, left side bearing)
        width, lsb = hmtx_table[glyph_base_name]
        hmtx_table[new_name] = (width, lsb)  # lsb = 0 é comum, mas copiamos o original

        # 4. Atualiza as subtabelas cmap
        for subtable in cmap_tables:
            if subtable.format in (4, 12):
                subtable.cmap[ch] = new_name

        print(f"✅ {new_name} criado para U+{ch:04X}")

    # Atualiza o número total de glyphs na tabela maxp
    maxp_table.numGlyphs = len(glyf_table.glyphs)

    # Opcional: atualiza a ordem global da fonte (para consistência)
    font.setGlyphOrder(glyf_table.glyphOrder)

    print(f"\n💾 Salvando nova fonte em: {fonte_saida}")
    font.save(fonte_saida)
    font.close()
    print("Pronto!")

if __name__ == "__main__":
    main()