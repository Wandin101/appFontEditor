# Ferramenta Híbrida de Correção de Fontes para Game Dev

Este projeto resolve o problema de **caracteres ausentes em fontes `.ttf`/`.otf`** (acentos, cedilha, etc.) para uso em engines como libGDX.  
Ele detecta automaticamente os glifos faltantes e os adiciona à fonte **via glifos vetoriais achatados** (flattened), garantindo compatibilidade total com o FreeType do libGDX.

## 🚀 Como funciona

1. **Programa em C (FreeType)**
   - Carrega a fonte e verifica quais caracteres PT‑BR estão ausentes.
   - Gera um arquivo `ausentes.json` com a lista de códigos Unicode.
   - Chama o script Python automaticamente.

2. **Script Python (fontTools)**
   - Lê o JSON e, para cada caractere prioritário (`á`, `ã`, `é`, `õ`, `ç`, `â`, `ê`, `ô`, etc.), cria um **glifo achatado** combinando a letra base e o respectivo acento/cedilha.
   - Os glifos de acento (`acute`, `tilde`, `cedilha`, `circumflex`) são gerados automaticamente se não existirem na fonte.
   - As posições dos acentos são ajustáveis manualmente (offsets Y).
   - Salva uma nova fonte `.ttf` com todos os caracteres adicionados.

## 🛠️ Requisitos

### Windows (com MSYS2)

- **MSYS2** com MinGW‑w64 (GCC, FreeType, json‑c)
  - Instale: `pacman -S mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-freetype mingw-w64-ucrt-x86_64-json-c`
- **Python 3.8+** com virtual environment (venv)
- Dependências Python: `fonttools`, `Pillow` (opcional, para debug)

### Linux / macOS

- Compilador C (gcc), FreeType, json‑c, Python 3, pip.

## 📦 Instalação

1. Clone o repositório e entre na pasta.
2. Crie os diretórios `entrada` e `saida`.
3. Crie o ambiente virtual Python:
   ```bash
   python -m venv venv
   source venv/bin/activate
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
