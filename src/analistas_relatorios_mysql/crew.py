import os
from crewai import Agent, Crew, LLM, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List

@CrewBase
class CrewAnalistaMysql():
    """Crew Analista MySQL"""

    agents: List[BaseAgent]
    tasks: List[Task]

    @staticmethod
    def _get_llm() -> LLM:
        model = os.getenv("MODEL", "ollama/qwen2.5:3b")
        
        if model.startswith("ollama/"):
            base_url = os.getenv("BASE_URL", "http://localhost:11434")
            return LLM(model=model, base_url=base_url)
        
        elif model.startswith("groq/"):
            return LLM(model=model, api_key=os.getenv("GROQ_API_KEY"))
        
        else:
            return LLM(model=model)

    @agent
    def gerente_crew(self) -> Agent:
        return Agent(
            config=self.agents_config['gerente_crew'],
            verbose=True,
            llm=self._get_llm(),
            allow_delegation=True,
        )
    
    @agent
    def analista_consultor(self) -> Agent:
        return Agent(
            config=self.agents_config['analista_consultor'],
            verbose=True,
            llm=self._get_llm(),
        )

    @agent
    def analista_relatorio(self) -> Agent:
        return Agent(
            config=self.agents_config['analista_relatorio'],
            verbose=True,
            llm=self._get_llm(),
        )


    @task
    def tarefa_consulta(self) -> Task:
        return Task(
            config=self.tasks_config['tarefa_consulta'],
        )

    @task
    def tarefa_relatorio(self) -> Task:
        return Task(
            config=self.tasks_config['tarefa_relatorio'],
            output_file='report.md'
        )

    @crew
    def crew(self) -> Crew:
        """Creates the CrewAnalistaMysql crew"""

        return Crew(
            agents=[self.analista_consultor(), self.analista_relatorio()],
            tasks=[self.tarefa_consulta(), self.tarefa_relatorio()], # Automatically created by the @task decorator
            process=Process.hierarchical,
            manager_agent=self.gerente_crew(),
            verbose=True,
            memory=True,
            # max_rpm=10,
            max_iter=10,
            # output_log_file=True
        )
