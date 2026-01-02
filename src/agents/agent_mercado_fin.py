from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.tools import YahooFinanceNewsTool

from src.models import AgenteFinanceiroState

from langgraph.graph import StateGraph

import yfinance as yf


class AgenteMercadoFinanceiro:

    """
    Docstring for AgenteMercadoFinanceiro
    Este agente analisa as noticias e cotações do mercado financeiro (Baseado no Yahoo Finance)
    """
    
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(model="gemini-flash-lite-latest")
        self.graph = self.montar_grafo()


    def montar_grafo(self):
        graph =  StateGraph(AgenteFinanceiroState)

        # graph.set_entry_point("tools")


        graph.add_node("extrair_ticker", self.extrair_ticker)

        graph.add_node("buscar_noticias", self.buscar_noticias)
        graph.add_node("resumir_noticias", self.resumir_noticias)

        graph.set_entry_point("extrair_ticker")
        graph.add_edge("extrair_ticker", "buscar_noticias")
        graph.add_edge("buscar_noticias", "resumir_noticias")


        graph.set_finish_point("resumir_noticias")

        return graph.compile()
    


    def resumir_noticias(self, state: AgenteFinanceiroState):

        system_prompt = """
        Você é um agente que monta resumos de noticias financeiras para um investidor.
        Baseado nas noticias e cotações fornecidas, gere uma análise concisa e objetiva das condições atuais do mercado financeiro.
        Foque em pontos importantes que possam impactar decisões de investimento

        Se o texto estiver em inglês, traduza para o português.
        """

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Noticias: {state['noticias']}"}
        ]

        response  = self.llm.invoke(messages)

        state["analises"] = [response.content]

        return state


    def buscar_noticias(self, state: AgenteFinanceiroState):

        if not state["ticker"]:
            return state
        

        noticias = yf.Ticker(state["ticker"]).news
        noticias = [noticia["content"]['title'] + "\n"  + noticia["content"]["summary"] for noticia in noticias]

        state["noticias"] = noticias
        
        return state
    

    def extrair_ticker(self, state: AgenteFinanceiroState):
        system_prompt = """
        Você é um agente que extrai o ticker da ação informado pelo usuário.
        Responda apenas com o ticker, sem explicações adicionais.
        
        Se for um ticker do Brasil, utilize o sufixo .SA (Exemplo: PETR4.SA)
        """


        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Mensagem do usuário: {state['messages'][-1]['content']}"}
        ]

        response  = self.llm.invoke(messages)
        ticker = response.content.strip()

        state["ticker"] = ticker


        return state


    def run(self, ticker):


        initial_state: AgenteFinanceiroState = {
            "messages": [
                {"role": "user", "content": f"Analise o mercado financeiro para o ticker: {ticker}"}
            ],
            "noticias": [],
            "cotacoes": {},
            "analises": []
        }


        final_state = self.graph.invoke(initial_state)



        return final_state["analises"]









