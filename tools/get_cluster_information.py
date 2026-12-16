
from langchain.tools import tool
from configparser import ConfigParser
import datetime
from kubernetes import client
from database.database_metric_requesting import cleanupmetrics
from database.database_metric_storing import build_metric_json_object

@tool('get_current_cluster_metrics',return_direct=False)
def get_current_cluster_metrics()->str:
    """
    Returns the most recent metrics possible directly from the cluster.
    """
    print("agent called 'get_current_cluster_metrics()'")
    fullmetrics = build_metric_json_object()
    currenttime = datetime.datetime.today().replace(microsecond=0)
    metrics = cleanupmetrics([[currenttime, fullmetrics]])
    return metrics


@tool('get_current_autoscaling_configs',return_direct=False)
def get_current_autoscaling_configs()->str:
    """
    Returns the configurations of all existing hpa autoscalers
    """
    print("agent called 'get_current_autoscaling_configs()'")
    parser = ConfigParser()
    parser.read("config.ini")
    section = "cluster"
    namespace = parser.get(section, "namespace")
    api = client.AutoscalingV2Api()

    hpastring = ""

    hpas = api.list_namespaced_horizontal_pod_autoscaler(namespace).items
    for hpa in hpas:
        hpastring += hpa.spec.scale_target_ref.name + ":\n"
        hpastring += "    minReplicas:" + str(hpa.spec.min_replicas) + " maxReplicas:" + str(hpa.spec.max_replicas) + "\n"
        metriclist = hpa.spec.metrics
        for metric in metriclist:
            hpastring += "    "+ str(metric.resource.name) + str(metric.resource.target.type) + ":"
            if metric.resource.target.type == "Utilization":
                hpastring += str(metric.resource.target.average_utilization) + " "
            else:
                hpastring += str(metric.resource.target.average_value) + " "
            hpastring += "\n"
    return hpastring


        

