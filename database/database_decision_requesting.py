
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
        decisionlist = entry.get("decision")
        for decision in decisionlist:
            if decision.get("name") in deploymentdict.keys():
                deploymentdict[decision.get("name")].append((decision.get("decisions"), timestamp))
            else:
                deploymentdict[decision.get("name")] = [(decision.get("decisions"),timestamp)]

    cleanedstring = ""
    for deploymentname, decisiondata in deploymentdict.items():
        cleanedstring += deploymentname + ":\n"
        for data in decisiondata:
            decisions = data[0]
            decisiontimestamp = data[1]
            for entryname, value in decisions.items():
                cleanedstring += entryname + ":" + str(value) + "   "
            cleanedstring += "timestamp:" + str(decisiontimestamp) + "\n"
    return cleanedstring