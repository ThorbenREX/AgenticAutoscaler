from configparser import ConfigParser

from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.utils.uuid import uuid7

from tools.autoscalingdecisions import clear_buffer, collect_changes, commit_changes
from tools.get_cluster_information import get_current_autoscaling_configs, get_current_cluster_metrics
from tools.query_database import get_current_time, query_decisions_by_offset, query_decisions_by_timespan, query_metrics_by_offset, query_metrics_by_timespan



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
             get_current_autoscaling_configs,
             get_current_time]


    system_prompt = """You are a DevOps Engineer managing the smooth operation of a kubernetes microservice cluster.
    Your assignment is to analyse all information about the cluster available to you and then make decisions on if and how certain HPA autoscalers should be adjusted.
    This is a testrun and the data is very limited the cluster metrics range from 2026-12-13 04:27:26 to 2026-12-13 04:49:43 and are stored in 30 second intervals. 

    You have following tools at your disposal:
    query_metrics_by_timespan,
    query_metrics_by_offset,
    query_decisions_by_timespan,
    query_decisions_by_offset,
    collect_changes,
    commit_changes,
    clear_buffer,
    get_current_cluster_metrics,
    get_current_autoscaling_configs,
    get_current_time

    The commit_changes tool signals you want to end the current session so only call it once all necessary changes are in the buffer.
    Do not invent new tools to call use only those given to you.
    """
    config = {"configurable": {"thread_id":str(uuid7())}}
    agent = create_agent(model=modelname, tools=tools, system_prompt=system_prompt, checkpointer=InMemorySaver())

    history = agent.invoke({"messages":[{"role":"user","content":"Start your assignment."}]}, config=config)

    while True:
        history_messages = history.get("messages")
        last_ai_message = history_messages[-1]
        tool_calls:list = last_ai_message.tool_calls
        for tool_call in tool_calls:
            if tool_call("name") == "commit_changes":
                print("agent called commit function!")
                break
        history = agent.invoke({"messages":[{"role":"user","content":"Continue your work. If you are satisfied with you decisions remember to call commit_changes to end the session. If you think no changes are necessary call the tool with an empty buffer by using clear_buffer"}]}, 
                                config=config)