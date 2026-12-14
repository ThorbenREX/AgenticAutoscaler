from langchain.tools import tool
import datetime
from database.database_metric_requesting import get_metrics_by_timespan, get_metrics_by_offset

@tool('query_metrics_by_timespan',description="Takes a starting time and an ending time." \
                                "Returns a list of all metrics collected during this timeframe or 'No metrics' if there are no metrics for this timeframe." \
                                "Format for both dates are YYYY-MM-DD hh:mm:ss" \
                                "The date chosen for starttime must be in the past.", return_direct=False)
def query_metrics_by_timespan(starttime, endtime):
    metricstring = get_metrics_by_timespan(starttime, endtime)
    if metricstring == "":
        return "No metrics"
    return metricstring


@tool('query_metrics_by_offset', description="Takes a timedelta of the format DD days")
def query_metrics_by_offset(days:int, hours:int, minutes:int, seconds:int):
    metricstring = get_metrics_by_offset(days, hours, minutes, seconds)
    if metricstring == "":
        return "No metrics"
    pass

@tool('get_current_time',description="Returns a string containing the current system time", return_direct=False)
def get_current_time() -> str:
    return str(datetime.datetime.now().replace(microsecond=0))