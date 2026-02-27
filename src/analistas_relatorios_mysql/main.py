import sys
import warnings

from analistas_relatorios_mysql.crew import CrewAnalistaMysql

def run():
    """
    Executa a crew de analistas MySQL e gera relatorio
    """
    inputs = {
        'topic': 'Me dê um relatório de quais são os melhores produtos em quantidade vendida'

    }

    try:
        CrewAnalistaMysql().crew().kickoff(inputs=inputs)
    except Exception as e:
        print(f"Erro ao executar a crew: {e}")