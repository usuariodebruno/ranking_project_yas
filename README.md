# Ranking Destrava 21

Este projeto é uma aplicação web desenvolvida em Django que exibe um ranking dinâmico de participantes. Os dados são lidos em tempo real de uma planilha do Google Sheets, processados com a biblioteca Pandas e apresentados em uma interface limpa e responsiva.

**Link para o projeto em produção:** [destrava21.pythonanywhere.com](https://destrava21.pythonanywhere.com/)

## ✨ Principais Funcionalidades

*   **Dados Dinâmicos:** O ranking é atualizado automaticamente a partir de uma planilha do Google Sheets.
*   **Interface Responsiva:** O layout se adapta a diferentes tamanhos de tela, de desktops a celulares, utilizando Bootstrap 5.
*   **Cache:** Implementa um sistema de cache para evitar requisições excessivas à API do Google, melhorando a performance.
*   **Design Personalizado:** Inclui fontes e identidade visual customizadas para a marca Destrava 21.

## 🛠️ Tecnologias Utilizadas

*   **Backend:** Python, Django
*   **Frontend:** HTML, CSS, Bootstrap 5
*   **Análise de Dados:** Pandas, NumPy
*   **Integração:** Google Sheets API, gspread
*   **Servidor de Produção:** Gunicorn, Whitenoise
*   **Hospedagem:** PythonAnywhere

## 🚀 Guia do Desenvolvedor

Siga os passos abaixo para configurar e rodar o projeto em seu ambiente de desenvolvimento local.

### Pré-requisitos

*   Python 3.12 ou superior
*   Git

### Passo a Passo

1.  **Clone o Repositório**
    ```bash
    git clone https://github.com/usuariodebruno/ranking_project_yas.git
    cd ranking_project_yas
    ```

2.  **Crie e Ative um Ambiente Virtual**
    ```bash
    # Linux / macOS
    python3 -m venv .venv
    source .venv/bin/activate

    # Windows
    python -m venv .venv
    .\.venv\Scripts\activate
    ```

3.  **Instale as Dependências**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configuração da API do Google (Essencial)**

    Para que o projeto consiga ler a planilha, você precisa de credenciais de uma Conta de Serviço do Google.

    a. **Crie um Projeto no Google Cloud Console:**
       - Acesse o [Google Cloud Console](https://console.cloud.google.com/) e crie um novo projeto.

    b. **Ative as APIs Necessárias:**
       - No painel do seu projeto, vá para "APIs & Services" > "Enabled APIs & services".
       - Clique em "+ ENABLE APIS AND SERVICES" e ative a **"Google Sheets API"** e a **"Google Drive API"**.

    c. **Crie uma Conta de Serviço:**
       - Vá para "APIs & Services" > "Credentials".
       - Clique em "Create Credentials" > "Service account".
       - Dê um nome para a conta (ex: `ranking-reader`) e clique em "Create and Continue", depois em "Done".

    d. **Gere a Chave JSON:**
       - Na lista de credenciais, encontre a conta de serviço que você criou e clique nela.
       - Vá para a aba "KEYS", clique em "Add Key" > "Create new key".
       - Escolha o formato **JSON** e clique em "Create". Um arquivo `.json` será baixado.

    e. **Posicione e Renomeie o Arquivo:**
       - Renomeie o arquivo baixado para `credentials.json`.
       - Mova este arquivo para a **raiz do seu projeto Django**, no mesmo nível que `manage.py`.

    f. **Compartilhe a Planilha:**
       - Abra o arquivo `credentials.json` e copie o valor da chave `"client_email"`.
       - Abra sua planilha do Google Sheets, clique em "Share" (Compartilhar) e cole o email da conta de serviço, dando a ela permissão de **"Viewer"** (Leitor).

5.  **Rode o Servidor de Desenvolvimento**
    ```bash
    python manage.py runserver
    ```
    Acesse `http://127.0.0.1:8000/` em seu navegador.

## ☁️ Deploy no PythonAnywhere

Este projeto está configurado para deploy na plataforma PythonAnywhere.

### Alterações no `settings.py` para Produção

Antes de subir, certifique-se de que seu arquivo `config/settings.py` está ajustado para produção:

```python
# config/settings.py

# ...
import os

# A SECRET_KEY é lida de uma variável de ambiente
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY')

# O modo Debug deve ser FALSO em produção
DEBUG = False

# Adicione o seu domínio do PythonAnywhere
ALLOWED_HOSTS = ['seu-usuario.pythonanywhere.com']

# ...
# Configuração do WhiteNoise para servir arquivos estáticos
STATIC_ROOT = BASE_DIR / 'staticfiles'
STORAGES = {
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}
```

### Passos do Deploy

1.  **Faça o `push` do seu código** para o GitHub.
2.  **No Bash Console do PythonAnywhere:**
    - Clone seu repositório: `git clone https://github.com/seu-usuario/seu-repositorio.git`
    - Crie um ambiente virtual: `mkvirtualenv --python=/usr/bin/python3.12 meu-app-venv`
    - Instale as dependências: `pip install -r requirements.txt`
3.  **Na aba "Web":**
    - Crie uma nova "Web App" com configuração **Manual** e Python 3.12.
    - **Configure o arquivo WSGI:** Na seção "Code", clique no link do arquivo WSGI (ex: `/var/www/seu-usuario_pythonanywhere_com_wsgi.py`) e substitua todo o conteúdo pelo código abaixo:
      ```python
      # WSGI Configuration

      import os
      import sys

      # Adiciona o caminho do projeto ao Python Path
      # Substitua 'seu-usuario' e 'seu-repositorio' pelos seus nomes
      path = '/home/seu-usuario/seu-repositorio'
      if path not in sys.path:
          sys.path.insert(0, path)

      # Ativa o ambiente virtual
      # Substitua 'seu-usuario' e 'meu-app-venv' pelos seus nomes
      activate_this = '/home/seu-usuario/.virtualenvs/meu-app-venv/bin/activate_this.py'
      with open(activate_this) as f:
          code = compile(f.read(), activate_this, 'exec')
          exec(code, dict(__file__=activate_this))

      # Define o arquivo de settings do Django
      os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'

      # Inicia a aplicação WSGI
      from django.core.wsgi import get_wsgi_application
      application = get_wsgi_application()
      ```
    - Na seção **"Environment variables"**, crie a variável `DJANGO_SECRET_KEY` e cole sua chave secreta.
4.  **Na aba "Files":**
    - Faça o upload do seu arquivo `credentials.json` para a pasta raiz do projeto.
5.  **No Bash Console novamente:**
    - Execute `python manage.py collectstatic` para reunir todos os arquivos estáticos.
6.  **De volta à aba "Web":**
    - Mapeie a URL `/static/` para o diretório `/home/seu-usuario/seu-repositorio/staticfiles`.
    - Clique no botão verde **"Reload"** para aplicar as alterações.

## ⚠️ Solução de Problemas Comuns no Deploy (PythonAnywhere)

Durante o deploy, você pode encontrar alguns erros. Aqui estão as soluções para os mais comuns:

### Erro: `ModuleNotFoundError: No module named 'whitenoise'` (ou outro pacote)

-   **Causa:** Você está tentando executar um comando (`python manage.py collectstatic`, por exemplo) fora do ambiente virtual do projeto.
-   **Solução:** Ative o ambiente virtual antes de executar o comando.
    ```bash
    workon meu-app-venv  # Substitua 'meu-app-venv' pelo nome do seu ambiente
    python manage.py collectstatic
    ```

### Erro: `OSError: [Errno 122] Disk quota exceeded`

-   **Causa:** O espaço em disco da sua conta gratuita (512MB) esgotou durante a instalação dos pacotes.
-   **Solução:** Libere espaço removendo caches e ambientes virtuais antigos. Execute os comandos no Bash Console:
    1.  Limpar cache do `pip`:
        ```bash
        pip cache purge
        ```
    2.  Remover cache geral do sistema:
        ```bash
        rm -rf ~/.cache
        ```
    3.  Remover ambientes virtuais antigos que não estão em uso:
        ```bash
        # Primeiro, liste os ambientes para ver quais existem
        lsvirtualenv
        # Depois, remova o que não for mais usar
        rmvirtualenv nome_do_ambiente_antigo
        ```

### Erro: `Something went wrong :-(` (Erro 500)

-   **Causa:** Este é um erro genérico. Verifique o **Error Log** na aba "Web" do PythonAnywhere para encontrar a causa específica.
-   **Causa Comum:** `FileNotFoundError: ... activate_this.py`. Isso acontece se você recriou seu ambiente virtual e o arquivo de configuração WSGI ainda aponta para o nome do ambiente antigo que foi deletado.
-   **Solução:** Edite o **arquivo de configuração WSGI** na aba "Web" e atualize o caminho para o nome do seu novo ambiente virtual (ex: de `meu-app-venv` para `.venv`).
