import datetime
import json
import threading
import psycopg2

def store_decision_storage_cursor(cursor:psycopg2.extensions.cursor):
    global storagecursor
    storagecursor = cursor

def store_decision(decisionobject):
    storagethread = threading.Thread(target=store_decision_thread,args=(decisionobject,))
    storagethread.start()


def store_decision_thread(storageobject:json):
    timestamp = datetime.datetime.today().replace(microsecond=0)
    storagecursor.execute("INSERT INTO decision_collection (time, decision) VALUES (%s, %s);", (timestamp, storageobject))


def processdecisions(validchanges:list):
    if validchanges == []:
        return
    storageobject = {"allchanges":validchanges}
    storageobject = json.dumps(storageobject)
    store_decision(storageobject)