# 🚀 Extrator de Imagens - API Uappi

Script Python para extrair automaticamente todas as URLs de imagens dos produtos cadastrados na plataforma Uappi e gerar uma planilha Excel organizada.

## 📋 Índice

- [Sobre o Projeto](#sobre-o-projeto)
- [Funcionalidades](#funcionalidades)
- [Pré-requisitos](#pré-requisitos)
- [Instalação](#instalação)
- [Configuração](#configuração)
- [Como Usar](#como-usar)
- [Estrutura da Planilha](#estrutura-da-planilha)
- [API da Uappi](#api-da-uappi)
- [Solução de Problemas](#solução-de-problemas)
- [Contribuição](#contribuição)

## 🎯 Sobre o Projeto

Este projeto automatiza o processo de extração de URLs de imagens de produtos da API Uappi, eliminando a necessidade de fazer requisições manuais no Postman. O script gerencia automaticamente:

- Autenticação na API
- Paginação para buscar todos os produtos
- Extração de URLs de imagens (principais e full)
- Geração de planilha Excel organizada

## ✨ Funcionalidades

- **Autenticação Automática**: Realiza login na API usando apiKey e secretKey
- **Busca Completa**: Obtém todos os produtos usando paginação automática
- **Extração Inteligente**: Identifica imagens principais e em alta resolução
- **Planilha Organizada**: Gera Excel com 6 abas diferentes
- **Controle de Rate Limiting**: Pausa entre requisições para não sobrecarregar a API
- **Logs Detalhados**: Acompanhe o progresso em tempo real
- **Tratamento de Erros**: Gerencia falhas de conexão e dados inválidos

## 🔧 Pré-requisitos

- Python 3.7 ou superior
- Acesso à API da Uappi com:
  - apiKey (chave pública)
  - secretKey (chave privada)
- Conexão com internet

## 📦 Instalação

### 1. Clone ou baixe o script

Salve o arquivo como `extrator_uappi.py`

### 2. Instale as dependências

No terminal/prompt, execute:

```bash
pip install requests pandas openpyxl
```

**Se o comando `pip` não funcionar, tente:**
```bash
python -m pip install requests pandas openpyxl
```

**ou:**
```bash
py -m pip install requests pandas openpyxl
```

## ⚙️ Configuração

### 1. Obter Chaves de API

No painel administrativo da Uappi:
1. Acesse a seção de **API/Integrações**
2. Localize ou gere suas chaves:
   - `apiKey` (chave pública)
   - `secretKey` (chave privada)

### 2. Configurar o Script

1. **Copie o arquivo de configuração:**
   ```bash
   cp config.example.py config.py
   ```

2. **Edite o arquivo `config.py`** com suas credenciais reais:
   ```python
   UAPPI_CONFIG = {
       'BASE_URL': 'https://sua-loja.com.br',
       'API_KEY': 'sua_api_key_real',
       'SECRET_KEY': 'sua_secret_key_real'
   }
   ```

**⚠️ IMPORTANTE**: O arquivo `config.py` contém suas chaves privadas e **NÃO** será enviado para o GitHub (está no `.gitignore`).

## 🚀 Como Usar

### Executar o Script

No terminal, navegue até a pasta do script e execute:

```bash
python extrator_uappi.py
```

### Acompanhar o Progresso

O script mostrará logs detalhados:

```
🚀 EXTRATOR DE IMAGENS UAPPI 🚀
==================================================
🔐 Fazendo autenticação...
✅ Autenticação realizada com sucesso!
📊 Verificando total de produtos...
📈 Total de produtos encontrados: 1250
🔄 Iniciando busca de todos os produtos...
📄 Buscando página 1 (produtos 1 a 100)...
   ✅ Obtidos 100 produtos desta página
📄 Buscando página 2 (produtos 101 a 200)...
   ✅ Obtidos 100 produtos desta página
...
🖼️ Extraindo URLs das imagens...
📊 Estatísticas da extração:
   • Total de produtos: 1250
   • Produtos com imagens: 1180
   • Produtos sem imagens: 70
   • Total de imagens extraídas: 3420
💾 Salvando dados em: uappi_product_images_20241204_143022.xlsx
✅ Planilha salva com sucesso!
🎉 PROCESSO CONCLUÍDO COM SUCESSO!
```

## 📊 Estrutura da Planilha

O arquivo Excel gerado contém 6 abas organizadas:

### 1. **Todas_Imagens**
- Dados completos de todas as imagens
- Inclui informações do produto e detalhes da imagem

### 2. **Imagens_Principais** 
- Apenas imagens principais (thumbnails)
- Usado para listagens e catálogos

### 3. **Imagens_Full**
- Apenas imagens em alta resolução
- Ideal para visualização detalhada

### 4. **URLs_Simples**
- Formato simplificado: Produto + SKU + URL
- Fácil para importações rápidas

### 5. **Produtos_Sem_Imagens**
- Lista produtos que não possuem imagens
- Útil para identificar produtos incompletos

### 6. **Estatisticas**
- Resumo geral dos dados extraídos
- Métricas e contadores

### Campos Principais

| Campo | Descrição |
|-------|-----------|
| `produto_id` | ID único do produto |
| `produto_nome` | Nome do produto |
| `produto_sku` | SKU do produto |
| `produto_ativo` | Status ativo/inativo |
| `tipo_imagem` | Tipo: 'principal', 'full' ou 'sem_imagem' |
| `image_url` | URL da imagem |
| `posicao` | Ordem da imagem no produto |
| `image_label` | Rótulo/descrição da imagem |

## 🔌 API da Uappi

### Fluxo de Autenticação

1. **POST** `/api/v2/auth`
   - Headers: `App-Token: wapstore`
   - Body: `{"apiKey": "...", "secretKey": "..."}`
   - Retorna: Token JWT válido por 30 minutos

2. **GET** `/api/v2/products`
   - Headers: `Authorization: Bearer {token}`
   - Parâmetros: `offset` e `limit` para paginação

### Estrutura de Resposta

```json
{
  "produtos": [
    {
      "id": 123,
      "nome": "Produto Teste",
      "sku": "PROD-001",
      "midias": {
        "imagens": [
          {
            "id": 456,
            "url": "https://loja.com/imagem.jpg",
            "ordem": 0
          }
        ],
        "full": [
          {
            "id": 789,
            "url": "https://loja.com/imagem_full.jpg",
            "ordem": 0
          }
        ]
      }
    }
  ],
  "info": {
    "offset": 0,
    "limit": 100,
    "total": 1250
  }
}
```

## 🔧 Solução de Problemas

### Erro: "Token inválido"
- Verifique se apiKey e secretKey estão corretas
- Confirme se as credenciais estão ativas no painel Uappi

### Erro: "pip não é reconhecido"
- Use: `python -m pip install ...`
- Ou: `py -m pip install ...`
- Verifique se Python está instalado

### Erro: "Nenhum produto encontrado"
- Verifique se existem produtos cadastrados
- Confirme se o endpoint está liberado para sua conta

### Script interrompido
- Token pode ter expirado (válido por 30 min)
- Execute novamente - o script fará nova autenticação

### Performance lenta
- Normal para muitos produtos (pausa entre requisições)
- Para +1000 produtos, pode levar 2-5 minutos

## 📈 Personalização

### Modificar campos extraídos

Edite a função `extract_image_urls()` para incluir outros campos:

```python
produto_info = {
    'produto_id': produto.get('id'),
    'produto_nome': produto.get('nome', ''),
    'produto_descricao': produto.get('descricaoCurta', ''),  # Novo campo
    'produto_categoria': produto.get('idCategoria'),         # Novo campo
    # ... outros campos
}
```

### Filtrar produtos

Adicione filtros na URL de busca:

```python
url = f"{self.base_url}/api/v2/products?offset={offset}&limit={limit}&sku=FILTRO"
```

### Formato de saída

Modifique a função `save_to_excel()` para:
- Adicionar novas abas
- Mudar formato (CSV, JSON)
- Aplicar formatação específica

## 🤝 Contribuição

Melhorias são bem-vindas! Algumas ideias:

- [ ] Interface gráfica (GUI)
- [ ] Filtros por categoria/marca
- [ ] Download automático das imagens
- [ ] Integração com Google Sheets
- [ ] Agendamento automático

## 📄 Licença

Este projeto é de uso livre. Adapte conforme sua necessidade.

## 📞 Suporte

Para dúvidas sobre a API Uappi, consulte a documentação oficial ou entre em contato com o suporte da plataforma.

---

**Última atualização**: Dezembro 2024  
**Versão**: 1.0  
**Compatibilidade**: Python 3.7+, API Uappi v2