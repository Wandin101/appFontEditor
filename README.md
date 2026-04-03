# 🖌️ Ferramenta Híbrida de Correção de Fontes para Game Dev

Este projeto resolve um problema comum em desenvolvimento de jogos: **caracteres ausentes em fontes** (especialmente acentos, cedilha, etc. para PT‑BR).  
Ele detecta automaticamente quais glifos faltam em uma fonte `.ttf`/`.otf` e permite inseri‑los (no MVP atual, duplica um glifo base existente, ex: a letra `a`).

## 🧠 Como funciona (visão geral)

1. **Programa em C** (com FreeType)
   - Carrega a fonte.
   - Verifica uma lista predefinida de caracteres PT‑BR.
   - Gera um arquivo JSON com os códigos Unicode dos ausentes.
   - Chama o script Python automaticamente.

2. **Script em Python** (com fontTools)
   - Lê o JSON.
   - Para cada caractere ausente, duplica o glifo da letra `a` (ou outro base).
   - Atualiza a tabela `cmap` da fonte.
   - Salva uma nova fonte corrigida.

> ⚠️ **Estado atual (MVP):** apenas duplica glifos existentes. Futuras versões permitirão upload de imagens personalizadas.

---

## 📦 Requisitos de sistema

### Para compilar e executar o código C (Windows)

- **MSYS2** com **MinGW‑w64** (inclui GCC, FreeType, json‑c)
  - [Baixar MSYS2](https://www.msys2.org/) – instale no padrão `C:\msys64`
  - Dentro do terminal **MSYS2 UCRT64** execute:
    ```bash
    pacman -S mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-freetype mingw-w64-ucrt-x86_64-json-c make
    ```

## 📦 Diretorio

appFontEditor/
├── .gitignore
├── README.md
├── requirements.txt
├── compile.ps1
├── detecta_fonte.c
├── corrige_fonte.py
├── entrada/
│ └── (coloque sua fonte aqui)
├── saida/
└── venv/ (se já criou)
