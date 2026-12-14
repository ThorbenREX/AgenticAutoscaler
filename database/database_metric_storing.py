from time import sleep
from collections import defaultdict
import datetime
import psycopg2
import kubernetes
from configparser import ConfigParser
import json
import threading


    

def start_storage_loop(databasecursor:psycopg2.extensions.cursor) -> threading.Thread:
    #TODO Create background-loop to fetch kubernetes metrics and store them in database
    kubernetes.config.load_kube_config()
    storagethread = threading.Thread(target=receive_and_store_cluster_metrics, args=(databasecursor,))
    storagethread.start()
    return storagethread




def receive_and_store_cluster_metrics(databasecursor):
    self_thread = threading.current_thread()
    while getattr(self_thread, "running", True):
        print("Storing metrics...")
        #Erhalte Metric JSON-Objekt
        metricobject = build_metric_json_object()
        #Speichere JSON-Objekt in Datenbank
        store_metrics(databasecursor,metricobject)
        sleep(30)



def build_metric_json_object() -> dict:
    
    parser = ConfigParser()
    parser.read("config.ini")
    cluster_information = {}
    section = "cluster"
    if parser.has_section(section):
        dataset = parser.items(section)
        for data in dataset:
            cluster_information[data[0]] = data[1]
    namespace = cluster_information["namespace"]
    
    deploymentarray = []
    
    deployments = get_all_deployments()
    for deployment in deployments:
        podmetrics = get_pod_metrics(deployment)
        deploymentreqlim = get_deployment_request_and_limits(deployment, namespace)
        cpurequest = deploymentreqlim.get("cpu-request")
        cpulimit = deploymentreqlim.get("cpu-limit")
        memrequest = deploymentreqlim.get("mem-request")
        memlimit = deploymentreqlim.get("mem-limit")

        deploymentarray.append({"name":deployment,"cpu-request":cpurequest,"cpu-limit":cpulimit,"mem-request":memrequest,"mem-limit":memlimit,"pods":podmetrics})

    return({"deployments":deploymentarray})




def store_metrics(databasecursor,metricobject):
    timestamp = datetime.datetime.today().replace(microsecond=0)
    jsonobject = json.dumps(metricobject)
    databasecursor.execute("INSERT INTO metric_collection (time, metric) VALUES (%s, %s);", (timestamp, jsonobject))


def get_pod_metrics(deploymentname, namespace="default") -> list:

    metrics_api = kubernetes.client.CustomObjectsApi()
    response = metrics_api.list_namespaced_custom_object(
        group="metrics.k8s.io",
        version="v1beta1",
        namespace=namespace,
        plural="pods",
        label_selector="run = {}".format(deploymentname)
    )
    result = []

    for item in response["items"]:
        containers = item["containers"]
        cleaned_containers = []
        for container in containers:
            cpu_usage = container["usage"].get("cpu","0n")
            mem_usage = container["usage"].get("memory","0Ki")
            cleaned_containers.append({"cpu":cpu_usage, "mem":mem_usage})

        
        result.append({"containers":cleaned_containers})  

    return result
    


def get_deployment_request_and_limits(deploymentname, namespace="default"):
    apps = kubernetes.client.AppsV1Api()
    deployment = apps.read_namespaced_deployment(deploymentname,namespace)
    
    pod_spec = deployment.spec.template.spec
    for container in pod_spec.containers or []:
        requests = (
            container.resources.requests
            if container.resources and container.resources.requests
            else {}
        )
        limits = (
            container.resources.limits
            if container.resources and container.resources.limits
            else {}
        )

    requests_and_limits = {}
    requests_and_limits["cpu-request"] = requests.get("cpu")
    requests_and_limits["cpu-limit"] = limits.get("cpu")
    requests_and_limits["mem-request"] = requests.get("memory")
    requests_and_limits["mem-limit"] = limits.get("memory")

    return requests_and_limits



def get_all_deployments(namespace="default") -> list[str]:
    apps = kubernetes.client.AppsV1Api()
    deployments = apps.list_namespaced_deployment(namespace).items
    deploymentlist = []
    for deployment in deployments:
        deploymentlist.append(deployment.metadata.name)
    return deploymentlist



def get_all_pods_by_deployment(namespace="default") -> defaultdict:
    apps = kubernetes.client.AppsV1Api()
    core = kubernetes.client.CoreV1Api()
    deployments = apps.list_namespaced_deployment(namespace).items
    replica_sets = apps.list_namespaced_replica_set(namespace).items
    pods = core.list_namespaced_pod(namespace).items

    # Map each ReplicaSet UID to its owning Deployment UID.
    replica_set_to_deployment = {}
    for rs in replica_sets:
        for owner in rs.metadata.owner_references or []:
            if owner.kind == "Deployment":
                replica_set_to_deployment[rs.metadata.uid] = owner.uid
                break

    # Group Pods under their owning Deployment.
    pods_by_deployment = defaultdict(list)
    for pod in pods:
        for owner in pod.metadata.owner_references or []:
            if owner.kind == "ReplicaSet":
                deployment_uid = replica_set_to_deployment.get(owner.uid)
                if deployment_uid:
                    pods_by_deployment[deployment_uid].append(pod)
                break
    
    return pods_by_deployment