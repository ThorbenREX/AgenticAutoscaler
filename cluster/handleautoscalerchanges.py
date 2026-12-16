from configparser import ConfigParser
from kubernetes import client
from database.database_decision_storing import processdecisions

def apply_autoscaling_changes(changebuffer:dict):
    parser = ConfigParser()
    parser.read("config.ini")
    section = "cluster"
    namespace = parser.get(section, "namespace")
    api = client.AutoscalingV1Api()

    valid_changes = []

    hpas = api.list_namespaced_horizontal_pod_autoscaler(namespace).items
    for deployment, element in changebuffer.items():
        changeelement = element.get("changes")
        reason = element.get("reason")
        targethpa = None
        for hpa in hpas:
            if hpa.spec.scale_target_ref and hpa.spec.scale_target_ref.kind == "Deployment" and hpa.spec.scale_target_ref.name == deployment:
                targethpa = hpa
        if targethpa is None:
            print("No HPA found for:" + str(deployment))
        else:
            patchbody = patch_body_builder(changeelement)
            api.patch_namespaced_horizontal_pod_autoscaler(targethpa.metadata.name,namespace,body=patchbody)
            valid_changes.append({"name":deployment,"changes":changeelement, "reason": reason}) 
    processdecisions(valid_changes)
    


def patch_body_builder(changelement:dict):

    metriclist = []
    specs = {}

    for metric, value in changelement.items():
        if value != -1:
            match metric:
                case "minReplicas": 
                    specs["minReplicas"]=value
                case "maxReplicas": 
                    specs["maxReplicas"]=value
                case "cpuUtilization":
                    cpuutilmetric = {"type":"Resource","resource":{"name":"cpu","target":{"type":"Utilization","averageUtilization":value}}}
                    metriclist.append(cpuutilmetric)

                case "cpuAverageUtilization":
                    cpuaveragemetric = {"type":"Resource","resource":{"name":"cpu","target":{"type":"AverageValue","averageValue":value}}}
                    metriclist.append(cpuaveragemetric)

                case "memoryUtilization":
                    memutilmetric = {"type":"Resource","resource":{"name":"memory","target":{"type":"Utilization","averageUtilization":value}}}
                    metriclist.append(memutilmetric)

                case "memoryAverageUtilization":
                    memaveragemetric = {"type":"Resource","resource":{"name":"memory","target":{"type":"AverageValue","averageValue":value}}}
                    metriclist.append(memaveragemetric)

    specs["metrics"]=metriclist

    body={"spec": specs}
    return body
