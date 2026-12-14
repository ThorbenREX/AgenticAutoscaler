from scalingagent import test_model
from database.database_setup import prepare_database_get_cursors
from database.database_metric_storing import start_storage_loop
from time import sleep
from database.database_metric_requesting import store_cursor, get_metrics_by_timespan, get_metrics_by_offset
import datetime
from tools.query_database import get_current_time

def main():
    print("Hello world!")
    database_cursors = prepare_database_get_cursors()
    store_cursor(database_cursors[0])
    #storage_thread = start_storage_loop(database_cursors[1])
    #sleep(120)
    #storage_thread.running = False
    print(get_metrics_by_offset(1,0,0,0))








if __name__ == "__main__":
    main()