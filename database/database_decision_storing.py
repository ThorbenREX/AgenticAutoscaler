import datetime
import json
import threading
import psycopg2

def store_decision_storage_cursor(cursor:psycopg2.extensions.cursor):
    global storagecursor
    storagecursor = cursor

def store_decision(decisionobject) -> threading.Thread:
    storagethread = threading.Thread(target=store_decision_thread,args=(decisionobject,))
    storagethread.start()
    return storagethread


def store_decision_thread(decisionsobject):
    timestamp = datetime.datetime.today().replace(microsecond=0)
    storagecursor.execute("INSERT INTO decision_collection (time, decision) VALUES (%s, %s);", (timestamp, decisionsobject))


def processdecisions(validchanges:list):
    if validchanges == []:
        return
    decisionobject = json.dumps({"decisions":validchanges})
    store_decision(decisionobject)