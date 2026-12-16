from langchain.tools import tool
import datetime
from database.database_metric_requesting import get_metrics_by_timespan, get_metrics_by_offset
from database.database_decision_requesting import get_decisions_by_timespan, get_decisions_by_offset

@tool('query_metrics_by_timespan', return_direct=False)
def query_metrics_by_timespan(starttime: str, endtime: str):
    """
    Args:
        starttime: String of the format YYYY-MM-DD hh:mm:ss. Has to be in the past.
        endtime String of the format YYYY-MM-DD hh:mm:ss. Has to be later than starttime.

    Returns:
        A list of all metrics collected during this timeframe ordered by their deployments or 'No metrics' if there are no metrics for this timeframe.
        CPU is given in n for nanocore 1/1000000000 of a CPU
        Memory is given in binary (K-,M-,G-)ibit units

    """
    print("agent called 'query_metrics_by_timespan({},{})'".format(starttime, endtime))
    metricstring = get_metrics_by_timespan(starttime, endtime)
    if metricstring == "":
        return "No metrics"
    return metricstring


@tool('query_metrics_by_offset', return_direct=False)
def query_metrics_by_offset(days:int, hours:int, minutes:int, seconds:int):
    """
    Returns all metrics collected inside a timeframe of +-5 minutes of the given timedelta from now.

    Args:
        days, hours, minutes, seconds: Declares how far the timeframe should be in the past.

    Returns:
        A string containing all metrics collected in the timeframe ordered by their deployment.
    """
    print("agent called 'query_metrics_by_offset({},{},{},{})'".format(days, hours, minutes, seconds))
    metricstring = get_metrics_by_offset(days, hours, minutes, seconds)
    if metricstring == "":
        return "No metrics"
    return metricstring

@tool('get_current_time', return_direct=False)
def get_current_time() -> str:
    """
    Returns a string containing the current system time
    """
    return str(datetime.datetime.now().replace(microsecond=0))

@tool('query_decisions_by_timespan', return_direct=False)
def query_decisions_by_timespan(starttime: str, endtime: str):
    """
        Args:
            starttime: String of the format YYYY-MM-DD hh:mm:ss. Has to be in the past.
            endtime String of the format YYYY-MM-DD hh:mm:ss. Has to be later than starttime.
    
        Returns:
            A list of all decisions made by previous sessions during this timeframe ordered by their deployments or 'No decisions' if there were no decisions made in this timeframe.
    
        """
    print("agent called 'query_decisions_by_timespan({},{})'".format(starttime, endtime))
    decisionsstring = get_decisions_by_timespan(starttime, endtime)
    if decisionsstring == "":
        return "No decisions"
    return decisionsstring



@tool('query_decisions_by_offset', return_direct=False)
def query_decisions_by_offset(days:int, hours:int, minutes:int, seconds:int):
    """
        Returns all decisions made inside a timeframe of +-5 minutes of the given timedelta from now.
    
        Args:
            days, hours, minutes, seconds: Declares how far the timeframe should be in the past.
    
        Returns:
            A string containing all decisions made during the timeframe ordered by their deployment.
        """
    print("agent called 'query_decisions_by_offset({},{},{},{})'".format(days, hours, minutes, seconds))
    decisionstring = get_decisions_by_offset(days, hours, minutes, seconds)
    if decisionstring == "":
        return "No decisions"
    return decisionstring