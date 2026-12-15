from scalingagent import run_one_agent_loop
from database.database_setup import prepare_database_get_cursors
from database.database_metric_storing import start_storage_loop
from database.database_metric_requesting import store_metric_query_cursor
from database.database_decision_requesting import store_decisions_query_cursor
from database.database_decision_storing import store_decision_storage_cursor
from tools.autoscalingdecisions import collect_changes, commit_changes
from tools.get_cluster_information import get_current_autoscaling_configs
import kubernetes

from cluster.handleautoscalerchanges import apply_autoscaling_changes


def main():
    kubernetes.config.load_kube_config()
    #print("Hello world!")
    #database_cursors = prepare_database_get_cursors()
    #store_metric_query_cursor(database_cursors[1])
    #store_decisions_query_cursor(database_cursors[3])
    #store_decision_storage_cursor(database_cursors[2])
    #storage_thread = start_storage_loop(database_cursors[0])
    #sleep(120)
    #storage_thread.running = False
    #run_one_agent_loop()
    
if __name__ == "__main__":
    main()