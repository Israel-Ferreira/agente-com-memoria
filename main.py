import schedule
import time

from dotenv import load_dotenv

from src.agents.agent_mercado_fin import AgenteMercadoFinanceiro

load_dotenv()



agente_mercado = AgenteMercadoFinanceiro()


def gerar_relatorio(ticker: str):
    conteudo = agente_mercado.run(ticker=ticker)

    with open(f"temp/output-{ticker}.md", "w") as f:
        f.write(conteudo[0])
    


def main():
    tickers = ["AAPL", "PETR4.SA", "VALE3.SA", "BPAC11.SA", "NVDA"]

    for ticker in tickers:
        schedule.every(3).minutes.do(gerar_relatorio, ticker=ticker)
    
    while True:
        schedule.run_pending()
        time.sleep(1)




if __name__ == "__main__":
    main()




