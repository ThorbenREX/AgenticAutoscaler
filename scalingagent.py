from configparser import ConfigParser

from langchain.agents import create_agent

from tools.autoscalingdecisions import clear_buffer, collect_changes, commit_changes
from tools.get_cluster_information import get_current_autoscaling_configs, get_current_cluster_metrics
from tools.query_database import query_decisions_by_offset, query_decisions_by_timespan, query_metrics_by_offset, query_metrics_by_timespan



def run_one_agent_loop():
    parser = ConfigParser()
    parser.read("config.ini")
    section = "agent"
    modelname = parser.get(section, "modelname")

    tools = [query_metrics_by_timespan,
             query_metrics_by_offset,
             query_decisions_by_timespan,
             query_decisions_by_offset,
             collect_changes,
             commit_changes,
             clear_buffer,
             get_current_cluster_metrics,
             get_current_autoscaling_configs]


    system_prompt = """You are a DevOps Engineer managing the smooth operation of a kubernetes microservice cluster.
    Your assignment is to analyse all information about the cluster available to you and then make decisions on if and how certain HPA autoscalers should be adjusted.
    This is a testrun and the data is very limited the cluster metrics range from 2026-12-13 04:27:26 to 2026-12-13 04:49:43 and are stored in 30 second intervals.
    There are no decisions to query as this is the first run. The goal of this run is for you to test all available tools.
    Only stop your task once you called every tool available by finishing with the commit_changes tools. 
    """

    agent = create_agent(model="ollama:llama3.1", tools=tools, system_prompt=system_prompt)
    print(agent.invoke({"messages":[{"role":"user","content":"Start your assignment."}]}))