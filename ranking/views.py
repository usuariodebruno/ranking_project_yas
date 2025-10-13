from django.shortcuts import render
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from django.conf import settings
import os
import pandas as pd
import io
from django.core.cache import cache # Importe o cache
from django.utils import timezone # Adicione este import

def get_ranking_data():
    """
    Busca e processa os dados de um arquivo .xlsx no Google Drive.
    """
    try:
        # Define os escopos de acesso
        scopes = ["https://www.googleapis.com/auth/drive.readonly"]
        
        # Caminho para o arquivo de credenciais
        creds_path = os.path.join(settings.BASE_DIR, 'credentials.json')
        creds = Credentials.from_service_account_file(creds_path, scopes=scopes)
        
        # Constrói o serviço da API do Google Drive
        service = build('drive', 'v3', credentials=creds)

        # --- IMPORTANTE: Nome exato do arquivo .xlsx ---
        file_name = "Destrava21_Pontuacao_Completa_AUTOMATIZADAA.xlsx"

        # Procura pelo arquivo no Drive
        response = service.files().list(
            q=f"name='{file_name}' and trashed=false",
            spaces='drive',
            fields='files(id, name)'
        ).execute()
        
        files = response.get('files', [])
        if not files:
            print(f"ERRO: Arquivo '{file_name}' não encontrado no Google Drive.")
            return None
        
        file_id = files[0].get('id')

        # Faz o download do conteúdo do arquivo em memória
        request = service.files().get_media(fileId=file_id)
        file_content = io.BytesIO()
        downloader = MediaIoBaseDownload(file_content, request)
        done = False
        while done is False:
            status, done = downloader.next_chunk()

        file_content.seek(0) # Volta para o início do "arquivo" em memória

        # Lê o arquivo Excel com pandas, especificando a aba e as colunas
        # Colunas B, C, D, F, G, H
        df = pd.read_excel(
            file_content, 
            sheet_name="Ranking Geral", 
            usecols="B:D,F:H", 
            header=0 # A primeira linha é o cabeçalho
        )
        
        # Renomeia as colunas para nomes mais fáceis de usar
        df.columns = ['metas_fixas', 'diarios', 'relampagos', 'nome', 'pontos', 'pontos_extra']
        
        # Remove linhas onde 'nome' ou 'pontos' são nulos
        df.dropna(subset=['nome', 'pontos'], inplace=True)

        # Converte as colunas para número, tratando erros
        df['pontos'] = pd.to_numeric(df['pontos'], errors='coerce').fillna(0).astype(int)
        df['metas_fixas'] = pd.to_numeric(df['metas_fixas'], errors='coerce').fillna(0).astype(int)
        df['diarios'] = pd.to_numeric(df['diarios'], errors='coerce').fillna(0).astype(int)
        df['relampagos'] = pd.to_numeric(df['relampagos'], errors='coerce').fillna(0).astype(int)
        df['pontos_extra'] = pd.to_numeric(df['pontos_extra'], errors='coerce').fillna(0).astype(int)

        # Ordena os dados e converte para o formato de dicionário
        ranking_data = df.sort_values(by='pontos', ascending=False).to_dict('records')
        
        # Lógica para calcular o ranking com empates
        last_score = -1
        last_rank = 0
        for i, player in enumerate(ranking_data):
            # A posição real é o número de jogadores à frente + 1
            current_rank = i + 1
            if player['pontos'] == last_score:
                # Se a pontuação for a mesma do anterior, usa o mesmo rank
                player['rank'] = last_rank
            else:
                # Se a pontuação for diferente, usa a posição atual como rank
                player['rank'] = current_rank
                last_rank = current_rank
            
            last_score = player['pontos']

        return ranking_data

    except Exception as e:
        print(f"Ocorreu um erro inesperado: {e}")
        return None


def ranking_view(request):
    """
    Renderiza a página de ranking, utilizando cache.
    """
    # Tenta pegar o dicionário completo do cache
    ranking_info = cache.get('ranking_info')
    
    ranking_data = None
    last_updated = None

    # Se os dados não estiverem no cache (for a primeira vez ou o cache expirou)
    if not ranking_info:
        ranking_data = get_ranking_data()
        # Apenas continue se get_ranking_data retornou dados
        if ranking_data is not None:
            last_updated = timezone.now()
            # Salva um dicionário com os dados e a data no cache
            cache.set('ranking_info', {'data': ranking_data, 'updated_at': last_updated}, 7200)
    else:
        # Se estiver no cache, extrai os dados e a data
        ranking_data = ranking_info.get('data')
        last_updated = ranking_info.get('updated_at')

    context = {
        'ranking': ranking_data,
        'last_updated': last_updated  # Passa a data para o template
    }
    return render(request, 'ranking/index.html', context)
