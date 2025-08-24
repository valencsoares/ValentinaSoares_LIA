# Projeto LIA

## Descrição
Projeto desenvolvido para o Processo Seletivo do Laboratório de Inteligência Artificial. O projeto utiliza a linguagem Python para obter as súmulas que tenham consonância com a ementa dada pelo prompt do usuário.

## Estrutura do Projeto
- `projeto.py` → script principal que roda a aplicação.
- `funcoes.py` → funções auxiliares utilizadas no projeto.
- `prompt.txt` → arquivo onde o usuário insere o prompt.
- `.env` → arquivo com variáveis de ambiente (não versionado).

## Pré-requisitos
- Python 3.10 ou superior


## Instalação

1. Clone o repositório:

```bash
git clone <https://github.com/valencsoares/ValentinaSoares_LIA.git>
```

2. Crie e ative um ambiente virtual:

```bash
python -m venv .venv
# Windows
.\.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

3. Instale as dependências:
```bash
pip install requests beautifulsoup4 python-dotenv langchain google-generativeai
```
