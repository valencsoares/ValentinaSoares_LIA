import re
import os
from urllib.parse import urlencode, quote_plus
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv

load_dotenv()

os.getenv("LANGCHAIN_API_KEY")
os.getenv("GOOGLE_API_KEY")

llm = init_chat_model("gemini-2.5-flash", model_provider="google_genai")

def extrairEmenta(prompt):
    promptIA = f"""
    Sua única tarefa é extrair a ementa completa do texto a seguir.
    Ignore qualquer texto introdutório como 'analisando a seguinte ementa' ou 'na ementa a seguir'.
    Responda apenas com o texto da ementa, sem formatação ou explicações.
    Se a ementa não puder ser encontrada, responda APENAS 'NÃO ENCONTRADO'.
    A ementa pode conter palavras em maiúsculas e minúsculas, independentemente identifique o que faz parte dela e o que é apenas escrita do usuário e ignore.

    Texto: {prompt}

    Ementa extraída:
    """
    response = llm.invoke(promptIA)
    if "NÃO ENCONTRADO" in response.content:
        return None
    return response.content.strip()

def gerarPalavrasChaves(ementa):
    prompt = f"""
    Analise a ementa jurídica a seguir e liste os 2 termos ou conceitos mais relevantes para o assunto.
    Se não for fornecida a ementa, retorne "NAO"
    Caso seja fornecida, os termos devem ser 1 palavra, eles devem ser estritamente escolhidos de forma a conseguirem abranger totalmente o assunto da Ementa.
    Assim, os termos não devem ser algo como "tráfico de drogas", se a ementa fala de tráficos, priorize dar como palavra tráfico, se for sobre drogas, priorize retorna "droga", a mesma ideia se baseia para outros contextos da ementa.
    Responda apenas com os termos, separados por vírgulas e/ou espaço, sem numeração e explicações.
    É extremamente importante listar os termos sem seus devidos acentos, por exemplo "tráfico" tem acento no "a", então você deve listar como "trafico", e a mesma regra se aplica a qualquer palavra.
    Uma palavra chave proibida é "Direito", apenas se esta for totalmente e a mais relevante da ementa.

    Ementa para ser analisada: {ementa}

    Liste os termos SEM caracteres especiais
    """
    response = llm.invoke(prompt)
    palavras = response.content.strip()
    print("Palavras-chaves geradas: ", palavras)
    return palavras

def constroiURL(ementa):
    url_base = "https://scon.stj.jus.br/SCON/pesquisar.jsp"

    parametros_padrao = {
        'operador': 'e',
        'b': 'SUMU',
        'ordenacao': 'NUM',
        'thesaurus': 'JURIDICO',
        'l': '676',
        'i': '1',
        'p': 'true',
        'inde': ''
    }

    print("gerando palavras-chaves da ementa para passar na URL")
    palavrasChaves = gerarPalavrasChaves(ementa)
    parametros_padrao['livre'] = palavrasChaves
    query_string = urlencode(parametros_padrao, quote_via=quote_plus)
    url_final = f"{url_base}?{query_string}"
    print(f"URL construída: {url_final}")
    return url_final

def dicSumulas(todas):
    sumulas = {}
    for sumula in todas:
        if 'clsINDE' not in sumula.prettify():
            numSumu = sumula.find('span', {'class': 'numeroSumula'})
            num = re.sub("<.*?>", "", str(numSumu))
            #print("numero: ", num_sumu)
            ramoSumu = sumula.find('span', {'class': 'ramoSumula'})
            ramo = re.sub("<.*?>", "", str(ramoSumu))
            materia, sep, titulo = str(ramo).partition('-')
            if 'clsVerbete' not in sumula.prettify():
                textSumu = sumula.find('div', {'class': 'blocoVerbete'})
                text = re.sub(str(ramoSumu), "", str(textSumu))
                text = re.sub("<.*?>", "", str(text))
                text = re.sub("\n", " ", str(text))
            else:
                text = sumula.find('span', {'class': 'clsVerbete'})
                text = re.sub("<.*?>", "", str(text))
                text = re.sub("\n", " ", str(text))
            #print("texto: ", text)

            sumulas[str(num).strip()] = {"texto": str(text).strip(), "materia": materia.strip(), "titulo": titulo.strip()}
    return sumulas