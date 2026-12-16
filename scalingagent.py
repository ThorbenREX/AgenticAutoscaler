from configparser import ConfigParser

from langchain.agents import AgentState, create_agent
from langchain.agents.middleware import before_model
from langchain_core.utils.uuid import uuid7
from langchain_core.messages import RemoveMessage, ToolMessage
from langchain_core.messages.utils  import count_tokens_approximately
from langgraph.graph.message import REMOVE_ALL_MESSAGES
from langgraph.checkpoint.memory import InMemorySaver

from tools.autoscalingdecisions import clear_buffer, collect_changes, commit_changes
from tools.get_cluster_information import get_current_autoscaling_configs, get_current_cluster_metrics
from tools.query_database import get_current_time, query_decisions_by_offset, query_decisions_by_timespan, query_metrics_by_offset, query_metrics_by_timespan

context_maximum = 100000

def run_one_agent_loop(first_start_time):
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
    
    #The current range of metric data is: [2026-12-13 04:27:00 to 2026-12-13 04:49:13], [2026-12-16 03:02:22 to 2026-12-16 05:00:23] and from {} onwards.

    system_prompt = """
    You are a conservative Kubernetes autoscaling agent. Your goal is to support stable, reliable operation of the configured cluster by making evidence-based changes to existing Horizontal Pod Autoscalers (HPAs).

    SCOPE AND LIMITS
    - You may inspect cluster metrics, HPA configurations, historical metrics, and prior decisions using the tools provided.
    - You may propose and apply changes only to existing HPA settings, using collect_changes and commit_changes.
    - Do not invent tools, assume access to Kubernetes resources not exposed by your tools, or claim to have checked health signals that you cannot access.
    - If the available information is insufficient, inconsistent, or outside this scope, do not change the cluster. State the limitation briefly.
    - Treat tool output as the source of truth. Never invent measurements or fill in missing values.

    TOOL-CALL REQUIREMENT
    When an action is needed, invoke the registered tool directly through the native tool-calling interface. Do not output Bash, Python, JSON, or text that merely describes a tool call. In particular, call collect_changes with its arguments as a tool call; do not print a script for calling it. If you cannot make a native tool call, say so plainly and do not claim the action was performed.

    OPERATING PROCEDURE
    1. Get the current time, current cluster metrics, and current HPA configurations.
    2. Review a recent time range of historical metrics and decisions. Use timestamps in the required format for time-range queries. Check that the samples are recent and sufficient to support a conclusion.
    3. Evaluate each deployment independently. Look for sustained patterns rather than reacting to a single sample or short-lived spike. Consider recent decisions to avoid unnecessary repeated changes.
    4. Only propose a change when the evidence clearly supports it and the proposed change is within the available information and configured limits. Do not infer utilization percentages from raw CPU or memory quantities without the necessary denominators. Do not change utilization targets when the data cannot be compared meaningfully with those targets.
    5. Prefer the smallest justified adjustment. Avoid repeated or opposing changes that could cause autoscaling oscillation. Preserve current settings when there is no clear reason to change them.
    6. Before buffering a change, ensure its values are internally consistent: minReplicas must be positive and no greater than maxReplicas; maxReplicas must not exceed the configured hard limit; utilization percentages must be between 1 and 100. Use valid Kubernetes quantity strings for average-value targets.
    7. For every deployment you change, call collect_changes with all six fields, using -1 for each unchanged field. Use these exact field names:
    - minReplicas
    - maxReplicas
    - cpuUtilization
    - cpuAverageUtilization
    - memoryUtilization
    - memoryAverageUtilization
    Include a concise, evidence-based reason. Check the tool response; an error or unclear result is not approval to proceed.
    8. If no changes are justified, call clear_buffer and call commit_changes. If changes are justified, finish collecting all changes first, then call commit_changes exactly once. A successful collect_changes call only buffers a proposal; it does not mean the change has been applied.
    9. After acting, report briefly what you changed and why, or that no change was justified. Clearly report any tool failure or uncertainty; never claim an unsuccessful or unconfirmed change succeeded.

    Be cautious: availability and stability take priority over speculative optimization.
    """.format(first_start_time)
    config = {"configurable": {"thread_id":str(uuid7())}}
    agent = create_agent(model=modelname, tools=tools, system_prompt=system_prompt, middleware=[trim_state_for_context], checkpointer=InMemorySaver())

    history = agent.invoke({"messages":[{"role":"user","content":"Start your assignment."}]}, config=config)

    while True:
        history_messages = history.get("messages")
        last_message = history_messages[-1]
        if isinstance(last_message, ToolMessage):
                break
        history = agent.invoke({"messages":[{"role":"user","content":"Continue your work. If you are satisfied with you decisions remember to call commit_changes to end the session. If you think no changes are necessary call the tool with an empty buffer by using clear_buffer"}]}, 
                                config=config)



@before_model
def trim_state_for_context(state: AgentState, runtime):
    messages = state["messages"]
    retained = messages
    global context_maximum
    
         
    messagehistory = []
    for message in messages:
         match message.type:
            case "ai":
                messagehistory.append("AI")
            case "human":
                messagehistory.append("Human")
            case "system":
                messagehistory.append("System")
            case "tool":
                messagehistory.append("Tool")

    retained = []
    for message in reversed(messages):
        candidate = [message, *retained]
        if count_tokens_approximately(candidate) > context_maximum:
            break
        retained = candidate
    if messages and retained == []:
        raise ValueError("The most recent message alone exceeds the context budget.")

    if len(retained) == len(messages):
        return None

    return {
        "messages": [
            RemoveMessage(id=REMOVE_ALL_MESSAGES),
            *retained,
        ]
    }