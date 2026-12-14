import datetime
import json
import threading
import psycopg2


def store_decision(cursor, decisionobject) -> threading.Thread:
    storagethread = threading.Thread(target=store_decision_thread,args=(cursor,decisionobject,))
    storagethread.start()
    return storagethread


def store_decision_thread(cursor:psycopg2.extensions.cursor, decisionsobject):
    timestamp = datetime.datetime.today().replace(microsecond=0)
    jsonobject = json.dumps(decisionsobject)
    cursor.execute("INSERT INTO decision_collection (time, decision) VALUES (%s, %s);", (timestamp, jsonobject))