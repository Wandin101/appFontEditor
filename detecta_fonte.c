/**
 * detecta_fonte.c
 * 
 * Uso: ./detecta_fonte <caminho_da_fonte> <caminho_json_saida>
 * Exemplo: ./detecta_fonte entrada/fonte_original.ttf ausentes.json
 * 
 * Este programa:
 * 1. Carrega uma fonte com FreeType
 * 2. Verifica quais caracteres de uma lista predefinida estão faltando
 * 3. Escreve um JSON com os caracteres ausentes
 * 4. Chama o script Python para corrigir a fonte
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ft2build.h>
#include FT_FREETYPE_H
#include <json-c/json.h>

const wchar_t CARACTERES_DESEJADOS[] = {

    L'ç', L'ã', L'õ', L'á', L'é', L'í', L'ó', L'ú', L'â', L'ê', L'ô',
    L'Ç', L'Ã', L'Õ', L'Á', L'É', L'Í', L'Ó', L'Ú', L'À', L'Â', L'Ê', L'Ô',
    0
};

// Função para verificar se um caractere existe na fonte
int caractere_existe(FT_Face face, wchar_t c) {
    FT_UInt glyph_index = FT_Get_Char_Index(face, c);
    return glyph_index != 0;
}

// Função para escrever o JSON com os caracteres ausentes
int escrever_json(const char *arquivo_json, const wchar_t *ausentes, int num_ausentes, const char *fonte_original, const char *fonte_saida) {
    struct json_object *root = json_object_new_object();
    
    // Adiciona caminhos
    json_object_object_add(root, "fonte_original", json_object_new_string(fonte_original));
    json_object_object_add(root, "fonte_saida", json_object_new_string(fonte_saida));
    
    // Cria array de caracteres ausentes (como strings hex)
    struct json_object *arr = json_object_new_array();
    for (int i = 0; i < num_ausentes; i++) {
        char hex[8];
        snprintf(hex, sizeof(hex), "0x%04X", (unsigned int)ausentes[i]);
        json_object_array_add(arr, json_object_new_string(hex));
    }
    json_object_object_add(root, "caracteres_ausentes", arr);
    
    // Salva em arquivo
    FILE *fp = fopen(arquivo_json, "w");
    if (!fp) {
        perror("Erro ao criar arquivo JSON");
        return -1;
    }
    fprintf(fp, "%s", json_object_to_json_string_ext(root, JSON_C_TO_STRING_PRETTY));
    fclose(fp);
    
    json_object_put(root);
    return 0;
}

int main(int argc, char *argv[]) {
    if (argc < 3) {
        fprintf(stderr, "Uso: %s <arquivo_fonte> <arquivo_json_saida>\n", argv[0]);
        return 1;
    }
    
    const char *fonte_path = argv[1];
    const char *json_path = argv[2];
    
// Gera nome da fonte de saída automaticamente
char fonte_saida[512];
// Extrai apenas o nome do arquivo sem caminho
const char *filename = strrchr(fonte_path, '/');
    if (!filename) filename = strrchr(fonte_path, '\\'); // Windows
    if (!filename) filename = fonte_path;
    else filename++; // pula a barra

// Copia para buffer
char base_name[256];
    strcpy(base_name, filename);

// Remove extensão .ttf ou .otf
char *dot = strrchr(base_name, '.');
    if (dot) *dot = '\0';

// Monta caminho de saída
snprintf(fonte_saida, sizeof(fonte_saida), "saida/%s_corrigida.ttf", base_name);
    
    // Inicializa FreeType
    FT_Library library;
    FT_Face face;
    int error;
    
    error = FT_Init_FreeType(&library);
    if (error) {
        fprintf(stderr, "Erro ao inicializar FreeType\n");
        return 1;
    }
    
    error = FT_New_Face(library, fonte_path, 0, &face);
    if (error == FT_Err_Unknown_File_Format) {
        fprintf(stderr, "Formato de fonte não suportado\n");
        return 1;
    } else if (error) {
        fprintf(stderr, "Fonte não encontrada ou corrompida: %s\n", fonte_path);
        return 1;
    }
    
    printf("Fonte carregada: %s\n", face->family_name);
    printf("Verificando caracteres PT-BR...\n");

    wchar_t ausentes[256];
    int num_ausentes = 0;
    
    for (int i = 0; CARACTERES_DESEJADOS[i] != 0; i++) {
        wchar_t c = CARACTERES_DESEJADOS[i];
        if (!caractere_existe(face, c)) {
            ausentes[num_ausentes++] = c;
            printf("❌ Ausente: %lc (U+%04X)\n", c, (unsigned int)c);
        } else {
            printf("✅ Presente: %lc\n", c);
        }
    }
    
    if (num_ausentes == 0) {
        printf("\n✅ Todos os caracteres estão presentes! Nada a corrigir.\n");
        FT_Done_Face(face);
        FT_Done_FreeType(library);
        return 0;
    }
    
    printf("\n🔧 %d caracteres ausentes. Gerando JSON...\n", num_ausentes);
    
    if (escrever_json(json_path, ausentes, num_ausentes, fonte_path, fonte_saida) != 0) {
        fprintf(stderr, "Falha ao escrever JSON\n");
        return 1;
    }
    
    printf("JSON salvo em: %s\n", json_path);
    
    // Limpeza
    FT_Done_Face(face);
    FT_Done_FreeType(library);
    
    // Chama o script Python
    char comando[1024];
    snprintf(comando, sizeof(comando), "venv\\Scripts\\python corrige_fonte.py %s", json_path);
    printf("\n🚀 Executando: %s\n", comando);
    int ret = system(comando);
    if (ret != 0) {
        fprintf(stderr, "Erro ao executar o script Python (código %d)\n", ret);
        return 1;
    }
    
    printf("\n✨ Fonte corrigida salva em: %s\n", fonte_saida);
    return 0;
}