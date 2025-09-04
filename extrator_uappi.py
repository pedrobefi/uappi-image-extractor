import requests
import pandas as pd
import json
from datetime import datetime
import time
import os

class UappiImageExtractor:
    def __init__(self, base_url, api_key, secret_key):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.secret_key = secret_key
        self.session = requests.Session()
        self.auth_token = None
        
        # Headers padrão
        self.session.headers.update({
            'App-Token': 'wapstore',
            'Content-Type': 'application/json'
        })
    
    def authenticate(self):
        """Faz autenticação e obtém token"""
        print("🔐 Fazendo autenticação...")
        
        auth_url = f"{self.base_url}/api/v2/auth"
        auth_data = {
            "apiKey": self.api_key,
            "secretKey": self.secret_key
        }
        
        try:
            response = self.session.post(auth_url, json=auth_data)
            response.raise_for_status()
            
            auth_response = response.json()
            self.auth_token = auth_response.get('token')
            
            if self.auth_token:
                # Adicionar token nos headers para próximas requisições
                self.session.headers.update({
                    'Authorization': f'Bearer {self.auth_token}'
                })
                print("✅ Autenticação realizada com sucesso!")
                return True
            else:
                print("❌ Token não encontrado na resposta")
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Erro na autenticação: {e}")
            return False
    
    def get_total_products(self):
        """Obtém o número total de produtos"""
        print("📊 Verificando total de produtos...")
        
        url = f"{self.base_url}/api/v2/products?offset=0&limit=1"
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            
            data = response.json()
            total = data.get('info', {}).get('total', 0)
            print(f"📈 Total de produtos encontrados: {total}")
            return total
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Erro ao obter total de produtos: {e}")
            return 0
    
    def fetch_products_batch(self, offset, limit=100):
        """Busca um lote de produtos"""
        url = f"{self.base_url}/api/v2/products?offset={offset}&limit={limit}"
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Erro ao buscar produtos (offset {offset}): {e}")
            return None
    
    def fetch_all_products(self):
        """Busca todos os produtos com paginação automática"""
        print("🔄 Iniciando busca de todos os produtos...")
        
        # Obter total de produtos
        total_products = self.get_total_products()
        if total_products == 0:
            return []
        
        all_products = []
        offset = 0
        limit = 100
        page = 1
        
        while offset < total_products:
            print(f"📄 Buscando página {page} (produtos {offset + 1} a {min(offset + limit, total_products)})...")
            
            batch_data = self.fetch_products_batch(offset, limit)
            
            if batch_data and 'produtos' in batch_data:
                products = batch_data['produtos']
                all_products.extend(products)
                
                # Info da página atual
                info = batch_data.get('info', {})
                print(f"   ✅ Obtidos {len(products)} produtos desta página")
                
                # Se não há mais produtos, sair do loop
                if len(products) < limit:
                    break
                    
            else:
                print(f"   ⚠️ Erro na página {page}, tentando próxima...")
            
            offset += limit
            page += 1
            
            # Pequena pausa para não sobrecarregar a API
            time.sleep(0.5)
        
        print(f"✅ Busca concluída! Total de produtos obtidos: {len(all_products)}")
        return all_products
    
    def extract_image_urls(self, products):
        """Extrai URLs das imagens dos produtos"""
        print("🖼️ Extraindo URLs das imagens...")
        
        image_data = []
        products_with_images = 0
        products_without_images = 0
        total_images = 0
        
        for produto in products:
            has_images = False
            
            # Informações básicas do produto
            produto_info = {
                'produto_id': produto.get('id'),
                'produto_nome': produto.get('nome', ''),
                'produto_sku': produto.get('sku', ''),
                'produto_ativo': produto.get('ativo', False),
                'produto_url': produto.get('url', ''),
                'produto_categoria_id': produto.get('idCategoria'),
                'produto_marca_id': produto.get('idMarca'),
                'produto_preco_por': produto.get('precos', {}).get('precoPor', 0)
            }
            
            # Extrair imagens principais
            midias = produto.get('midias', {})
            
            # Imagens principais (thumbnails)
            if midias.get('imagens'):
                for i, imagem in enumerate(midias['imagens']):
                    image_info = produto_info.copy()
                    image_info.update({
                        'tipo_imagem': 'principal',
                        'posicao': i + 1,
                        'image_id': imagem.get('id'),
                        'image_url': imagem.get('url', ''),
                        'image_label': imagem.get('label', ''),
                        'image_ordem': imagem.get('ordem', 0)
                    })
                    image_data.append(image_info)
                    has_images = True
                    total_images += 1
            
            # Imagens em alta resolução (full)
            if midias.get('full'):
                for i, imagem_full in enumerate(midias['full']):
                    image_info = produto_info.copy()
                    image_info.update({
                        'tipo_imagem': 'full',
                        'posicao': i + 1,
                        'image_id': imagem_full.get('id'),
                        'image_url': imagem_full.get('url', ''),
                        'image_label': imagem_full.get('label', ''),
                        'image_ordem': imagem_full.get('ordem', 0),
                        'image_descricao': imagem_full.get('descricao', '')
                    })
                    image_data.append(image_info)
                    has_images = True
                    total_images += 1
            
            # Contar produtos com/sem imagens
            if has_images:
                products_with_images += 1
            else:
                products_without_images += 1
                # Adicionar produto sem imagem para referência
                no_image_info = produto_info.copy()
                no_image_info.update({
                    'tipo_imagem': 'sem_imagem',
                    'posicao': 0,
                    'image_url': '',
                    'observacao': 'Produto sem imagens'
                })
                image_data.append(no_image_info)
        
        # Estatísticas
        print(f"📊 Estatísticas da extração:")
        print(f"   • Total de produtos: {len(products)}")
        print(f"   • Produtos com imagens: {products_with_images}")
        print(f"   • Produtos sem imagens: {products_without_images}")
        print(f"   • Total de imagens extraídas: {total_images}")
        
        return image_data
    
    def save_to_excel(self, image_data, filename=None):
        """Salva dados em planilha Excel com múltiplas abas"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"uappi_product_images_{timestamp}.xlsx"
        
        print(f"💾 Salvando dados em: {filename}")
        
        # Converter para DataFrame
        df = pd.DataFrame(image_data)
        
        # Criar arquivo Excel com múltiplas abas
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            
            # Aba 1: Todas as imagens
            df.to_excel(writer, sheet_name='Todas_Imagens', index=False)
            
            # Aba 2: Apenas imagens principais
            df_principais = df[df['tipo_imagem'] == 'principal']
            if not df_principais.empty:
                df_principais.to_excel(writer, sheet_name='Imagens_Principais', index=False)
            
            # Aba 3: Apenas imagens full
            df_full = df[df['tipo_imagem'] == 'full']
            if not df_full.empty:
                df_full.to_excel(writer, sheet_name='Imagens_Full', index=False)
            
            # Aba 4: Apenas URLs (formato simples)
            df_urls = df[df['image_url'] != ''][['produto_nome', 'produto_sku', 'tipo_imagem', 'image_url']].copy()
            if not df_urls.empty:
                df_urls.to_excel(writer, sheet_name='URLs_Simples', index=False)
            
            # Aba 5: Produtos sem imagens
            df_sem_imagens = df[df['tipo_imagem'] == 'sem_imagem']
            if not df_sem_imagens.empty:
                df_sem_imagens[['produto_nome', 'produto_sku', 'produto_id', 'observacao']].to_excel(
                    writer, sheet_name='Produtos_Sem_Imagens', index=False)
            
            # Aba 6: Estatísticas
            stats_data = []
            
            total_produtos = len(df['produto_id'].unique())
            produtos_com_imagem = len(df[df['image_url'] != '']['produto_id'].unique())
            produtos_sem_imagem = len(df[df['image_url'] == '']['produto_id'].unique())
            total_imagens = len(df[df['image_url'] != ''])
            
            stats_data.append(['Total de Produtos', total_produtos])
            stats_data.append(['Produtos com Imagens', produtos_com_imagem])
            stats_data.append(['Produtos sem Imagens', produtos_sem_imagem])
            stats_data.append(['Total de Imagens', total_imagens])
            stats_data.append(['Imagens Principais', len(df[df['tipo_imagem'] == 'principal'])])
            stats_data.append(['Imagens Full', len(df[df['tipo_imagem'] == 'full'])])
            
            df_stats = pd.DataFrame(stats_data, columns=['Métrica', 'Valor'])
            df_stats.to_excel(writer, sheet_name='Estatisticas', index=False)
        
        print(f"✅ Planilha salva com sucesso!")
        print(f"📁 Arquivo: {os.path.abspath(filename)}")
        
        return filename

def main():
    """Função principal"""
    print("🚀 EXTRATOR DE IMAGENS UAPPI 🚀")
    print("=" * 50)
    
    # Importar configurações
    try:
        from config import UAPPI_CONFIG, SETTINGS
        BASE_URL = UAPPI_CONFIG['BASE_URL']
        API_KEY = UAPPI_CONFIG['API_KEY']
        SECRET_KEY = UAPPI_CONFIG['SECRET_KEY']
    except ImportError:
        print("❌ ERRO: Arquivo 'config.py' não encontrado!")
        print("👉 Copie 'config.example.py' para 'config.py' e configure suas chaves")
        print("👉 Exemplo: cp config.example.py config.py")
        return
    except KeyError as e:
        print(f"❌ ERRO: Configuração {e} não encontrada no arquivo config.py")
        return
    
    # Validar se as chaves foram configuradas
    if API_KEY == "sua_api_key_aqui" or SECRET_KEY == "sua_secret_key_aqui":
        print("❌ ERRO: Você precisa configurar suas chaves de API!")
        print("👉 Edite o arquivo 'config.py' com suas credenciais reais")
        return
    
    # Criar instância do extrator
    extractor = UappiImageExtractor(BASE_URL, API_KEY, SECRET_KEY)
    
    try:
        # 1. Autenticar
        if not extractor.authenticate():
            print("❌ Falha na autenticação. Verifique suas chaves.")
            return
        
        # 2. Buscar todos os produtos
        products = extractor.fetch_all_products()
        if not products:
            print("❌ Nenhum produto encontrado.")
            return
        
        # 3. Extrair URLs das imagens
        image_data = extractor.extract_image_urls(products)
        if not image_data:
            print("❌ Nenhuma imagem encontrada.")
            return
        
        # 4. Salvar em Excel
        filename = extractor.save_to_excel(image_data)
        
        print("\n🎉 PROCESSO CONCLUÍDO COM SUCESSO!")
        print(f"📊 Dados salvos em: {filename}")
        
    except Exception as e:
        print(f"❌ Erro durante a execução: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

# INSTRUÇÕES DE INSTALAÇÃO:
"""
1. Instale as dependências necessárias:
   pip install requests pandas openpyxl

2. Configure suas chaves de API nas variáveis:
   - API_KEY
   - SECRET_KEY

3. Execute o script:
   python nome_do_arquivo.py
"""