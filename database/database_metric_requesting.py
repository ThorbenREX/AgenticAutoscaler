import psycopg2
import datetime

def get_metrics_by_timespan(cursor:psycopg2.extensions.cursor,startdatetime, enddatetime):   
    timespan_query = "SELECT * FROM metric_collection WHERE time BETWEEN %s and %s"
    cursor.execute(timespan_query,(startdatetime, enddatetime))
    returned_metrics = cursor.fetchall()
    cleanedmetrics = cleanupmetrics(returned_metrics)
    print(cleanedmetrics)


def get_metrics_by_offset(cursor:psycopg2.extensions.cursor,timedelta):
    currenttime = datetime.datetime.now().replace(microsecond=0)
    metric_interval = datetime.timedelta(minutes=5)

    starttime = currenttime-timedelta-metric_interval
    endtime = currenttime-timedelta+metric_interval

    offsetquery = "SELECT * FROM metric_collection WHERE time BETWEEN %s and %s"

    cursor.execute(offsetquery,(starttime,endtime))
    returned_metrics = cursor.fetchall()
    cleanedmetrics = cleanupmetrics(returned_metrics)
    print(cleanedmetrics)




def cleanupmetrics(rawmetrics:list) -> str:
    deploymentdict = {}
    for metric in rawmetrics:
        timestamp = metric[0]
        deploymentsobject = metric[1]
        deploymentarray = deploymentsobject.get("deployments")
        for deployment in deploymentarray:
            if deployment.get("name") in deploymentdict.keys():
                deploymentdict[deployment.get("name")].append((deployment.get("pods"),timestamp))
            else:
                deploymentdict[deployment.get("name")] = [(deployment.get("pods"),timestamp)]

    cleanedstring = ""
    for deploymentname, dictionarydata in deploymentdict.items():
        cleanedstring += deploymentname + ":\n"
        for data in dictionarydata:
            pods = data[0]
            metrictimestamp = data[1]
            for pod in pods:
                for container in pod.get("containers"):
                    cleanedstring += "      cpu: {} mem: {}, timestamp: {} \n".format(container.get("cpu"),container.get("mem"),metrictimestamp)

                    

    return cleanedstring