from funcoes import *
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore
import requests
from bs4 import BeautifulSoup
from langchain.schema import Document
from typing import List, TypedDict

def main():
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    vector_store = InMemoryVectorStore(embeddings)

    promptUsuario = ""
    with open('prompt.txt', 'r', encoding='utf-8') as f:
        promptUsuario = f.read().strip()

    print("Extraindo a ementa")
    ementaExtraida = extrairEmenta(promptUsuario)
    if ementaExtraida is None:
        print("Ementa não encontrada")
        return

    # Realiza a requisição GET
    try:
        print("Contruindo a URL")
        urlFinal = constroiURL(ementaExtraida)
        response = requests.get(urlFinal)

        soup = BeautifulSoup(response.text, 'html.parser')

        todasSumulas = soup.find_all('div', {'class': 'gridSumula'})

        print("Obtendo as súmulas retornadas para as palavras-chaves geradas")
        sumulas = dicSumulas(todasSumulas)

        if len(sumulas) == 0:
            print("Não há súmulas em consonância com a ementa dada")
            return

        docs = [
            Document(
                page_content=info["texto"],
                metadata={"numero": numero, "materia": info["materia"], "titulo": info["titulo"]}
            )
            for numero, info in sumulas.items()
        ]
        vector_store.add_documents(documents=docs)

        class State(TypedDict):
            question: str
            context: List[Document]
            answer: str

        def retrieve(state: State):
            retrieved_docs = vector_store.similarity_search(state["question"], k=3)
            return {"context": retrieved_docs}

        print("Análisando súmulas relacionadas ou não")
        def generate(state: State):
            docs_content = "\n\n".join(f"Súmula {doc.metadata['numero']}, {doc.metadata['materia']} - {doc.metadata['titulo']}: {doc.page_content}" for doc in state["context"])
            messages = f"""
            Você é um especialista em análise jurídica e sua tarefa é identificar quais súmulas têm a maior consonância com a ementa fornecida.
    
            Ementa: {state["question"]}
            
            Súmulas relacionadas: {docs_content}
            
            Instruções para a resposta:
            - Primeiramente, analise se a ementa fornecida contém conteúdo jurídico específico. Se a ementa for um modelo, um template, ou não possuir um assunto jurídico claro, responda apenas: "Não há súmulas em consonância com a ementa".
            - Se nenhuma súmula estiver diretamente relacionada com o conteúdo da ementa, responda apenas: "Não há súmulas em consonância com a ementa".
            - Caso haja súmulas em consonância, siga o padrão de resposta abaixo estritamente.
            - A resposta deve ter 2 + a quantidade de súmulas em consonância de parágrafos.
            - Não inclua qualquer frase de finalização ou saudação.
            
            [PRIMEIRO PARÁGRAFO]
            Se houver apenas uma súmula, inicie com: "A súmula que está em maior consonância com a ementa apresentada é:". Se houver mais de uma, use: "As súmulas que estão em maior consonância com a ementa apresentada são:".
            
            [SEGUNDO PARÁGRAFO]
            Liste cada súmula em uma nova linha, no formato "1. Súmula <número>, <materia - titulo>: <texto>".
            
            [TERCEIRO PARÁGRAFO E SEGUINTES]
            A partir do terceiro parágrafo, adicione um parágrafo de justificativa e relação entre a ementa e a(s) súmula(s), seguindo o padrão abaixo.
            Uma vez que a ementa dita sobre <breve descrição da ementa>, a súmula <número> relaciona-se pois <explicação> (faça o mesmo padrão para outras súmulas se existir mais de uma, tudo no mesmo parágrafo, essas outras súmulas devem ter sido previamente listadas).
            Depois dessa última fala não escreve mais nenhum novo parágrafo, NÃO ESCREVA mais nada.
            """
            response = llm.invoke(messages)
            return {"answer": response.content}

        #pipeline
        state = {"question": ementaExtraida, "context": [], "answer": ""}
        state.update(retrieve(state))
        state.update(generate(state))
        print()
        print("-----------------------------------------------------------------------------------")
        print(state["answer"])
        print("-----------------------------------------------------------------------------------")
        print()

    except requests.exceptions.RequestException as e:
        print(f"\nOcorreu um erro na requisição: {e}")

if __name__ == "__main__":
    main()