# config.example.py - Exemplo de Configuração
# Copie este arquivo para 'config.py' e preencha com suas credenciais reais

# Configurações da API Uappi
UAPPI_CONFIG = {
    'BASE_URL': 'https://sua-loja.com.br',     # URL da sua loja Uappi
    'API_KEY': 'sua_api_key_aqui',             # Sua API Key (chave pública)
    'SECRET_KEY': 'sua_secret_key_aqui'        # Sua Secret Key (chave privada)
}

# Configurações opcionais
SETTINGS = {
    'BATCH_SIZE': 100,           # Produtos por requisição (máximo 100)
    'REQUEST_DELAY': 0.5,        # Pausa entre requisições (segundos)
    'OUTPUT_FILENAME': None      # None = nome automático com timestamp
}