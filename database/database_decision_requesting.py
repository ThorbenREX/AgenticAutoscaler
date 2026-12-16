
import datetime

import psycopg2


def store_decisions_query_cursor(cursor:psycopg2.extensions.cursor):
    global agentcursor
    agentcursor = cursor


def get_decisions_by_timespan(starttime:str, endtime:str)->str:
    timespan_query = "SELECT * FROM decision_collection WHERE time BETWEEN %s and %s"
    agentcursor.execute(timespan_query,(starttime, endtime))
    returned_decisions = agentcursor.fetchall()
    cleaneddecisions = cleanupdecisions(returned_decisions)
    return cleaneddecisions


def get_decisions_by_offset(days:int,hours:int,minutes:int,seconds:int)->str:
    currenttime = datetime.datetime.now().replace(microsecond=0)
    metric_interval = datetime.timedelta(minutes=5)
    timedelta = datetime.timedelta(days=days,hours=hours,minutes=minutes,seconds=seconds)
    
    starttime = currenttime-timedelta-metric_interval
    endtime = currenttime-timedelta+metric_interval
    
    offsetquery = "SELECT * FROM decision_collection WHERE time BETWEEN %s and %s"
    
    agentcursor.execute(offsetquery,(starttime,endtime))
    returned_decisions = agentcursor.fetchall()
    cleaneddecisions = cleanupdecisions(returned_decisions)
    return cleaneddecisions


def cleanupdecisions(rawdecisions:list)->str:
    deploymentdict = {}
    for entry in rawdecisions:
        print(entry)
        timestamp = entry.get("time")
        storageobject = entry.get("decision")
        decisions = storageobject.get("allchanges")
        for decision in decisions:
            if decision.get("name") in deploymentdict.keys():
                deploymentdict[decision.get("name")].append((decision.get("changes"),decision.get("reason"), timestamp))
            else:
                deploymentdict[decision.get("name")] = [(decision.get("changes"), decision.get("reason"), timestamp)]

    cleanedstring = ""
    for deploymentname, decisiondata in deploymentdict.items():
        cleanedstring += deploymentname + ":\n"
        for data in decisiondata:
            decisions = data[0]
            reason = data[1]
            decisiontimestamp = data[2]
            for entryname, value in decisions.items():
                cleanedstring += entryname + ":" + str(value) + "   " + str(reason) + "   "
            cleanedstring += "timestamp:" + str(decisiontimestamp) + "\n"
    return cleanedstring