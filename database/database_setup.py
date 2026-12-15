from configparser import ConfigParser
import psycopg2

def get_database_information() -> {str, str}:
    parser = ConfigParser()
    parser.read("config.ini")
    database_information = {}
    section = "postgresql"
    if parser.has_section(section):
        dataset = parser.items(section)
        for data in dataset:
            database_information[data[0]] = data[1]
    return database_information

def connect_to_postgresql_database() -> psycopg2.extensions.connection:
    parameters = get_database_information()
    print("Connecting to Database...")
    connectionDSN = "dbname={0} user={1} host={2} port={3} password={4}".format(
                                                                        parameters["database"],
                                                                        parameters["user"],
                                                                        parameters["host"],
                                                                        parameters["port"],
                                                                        parameters["password"]) 
    connection = psycopg2.connect(connectionDSN)
    
    return connection

    
def setup_metric_table(cursor:psycopg2.extensions.cursor):
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS metric_collection(
            time TIMESTAMPTZ NOT NULL,
            metric JSONB NOT NULL
        );
        """)


def setup_decision_table(cursor:psycopg2.extensions.cursor):
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS decision_collection(
            time TIMESTAMPTZ NOT NULL,
            decision JSONB NOT NULL
        );
        """)    

def prepare_database_get_cursors() -> list[psycopg2.extensions.cursor]:
    connection = connect_to_postgresql_database()
    connection.autocommit = True
    decision_storage_cursor = connection.cursor()
    decision_query_cursor = connection.cursor()
    metric_storage_cursor = connection.cursor()
    metric_query_cursor = connection.cursor()
    setup_metric_table(metric_storage_cursor)
    setup_decision_table(decision_storage_cursor)

    return [metric_storage_cursor, metric_query_cursor, decision_storage_cursor, decision_query_cursor]

