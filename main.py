from scalingagent import test_model
from database.database_setup import prepare_database_get_cursors
from database.database_metric_storing import start_storage_loop
from time import sleep
from database.database_metric_requesting import get_metrics_by_offset, get_metrics_by_timespan

def main():
    print("Hello world!")
    database_cursors = prepare_database_get_cursors()
    #storage_thread = start_storage_loop(database_cursors[1])
    #sleep(120)
    #storage_thread.running = False








if __name__ == "__main__":
    main()