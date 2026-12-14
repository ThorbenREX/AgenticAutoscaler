from configparser import ConfigParser
import json
from langchain.tools import tool



changedict = {}
namearray = ["minreplicas","maxreplicas","cpuUtilization","cpuAverageUtilization","memoryUtilization","memoryAverageUtilization"]

@tool('collect_changes', description="Receives the name of a deployment and a json object explaining the change for the deployments autoscaling." \
                        "Stores all changes in a buffer until they are commited with commit_changes(). " \
                        "Returns 'SyntaxError' when json is wrongly formated, returns 'ValueError:field:reason' when a field has an incorrect value, returns 'Ok' when a correct change has been buffered." \
                        "Will not save partial changes from an incorrect json" \
                        "Correct object syntax: {{'minreplicas':a,'maxreplicas':b,'cpuUtilization':c,'cpuAverageUtilization':'d','memoryUtilization':e,'memoryAverageUtilization':'f'}}" \
                        "If no change to a specific element has to be made set the value to null",
                        return_direct=False)
def collect_changes(deploymentname, changejsonobject)->str:
    global changedict
    global namearray
    try:
        parsedobject = json.loads(changejsonobject)
    except ValueError:
        return "SyntaxError"

    returnmessage = "Ok"
    for name in namearray:
        founderror = validate_change(name, parsedobject.get(name))
        if founderror != "None":
            returnmessage = "ValueError"+founderror
            return returnmessage

    changedict[deploymentname] = changejsonobject
    return returnmessage



def validate_change(fieldname, value) -> str:
    match fieldname:
        case "minreplicas":
            if not isinstance(value, int):
                return "minreplicas:not_an_integer"
            else:
                if value < 1:
                    return "minreplicas:must_be_bigger_than_0"
        case "maxreplicas":
            if not isinstance(value, int):
                            return "minreplicas:not_an_integer"
            else:
                parser = ConfigParser()
                parser.read("../config.ini")
                section = "cluster"
                maxreplicalimit = parser.get(section, "maxreplicalimit")
                if value > maxreplicalimit:
                    return "maxreplicas:must_be_smaller_than_hard_limit_of_"+str(maxreplicalimit)
        case "cpuUtilization":
            if not isinstance(value, int):
                return "cpuUtilization:not_an_integer"
            else:
                if value < 1:
                    return "cpuUtilization:must_be_greater_than_1"
                if value > 100:
                    return "cpuUtilization:must_be_smaller_than_100"
        case "cpuAverageUtilization":
            if not isinstance(value, str):
                return "cpuAverageUtilization:not_a_valid_string"
            else:
                if value[-1] != "m":
                    return "cpuAverageUtilization:must_end_with_millicore_unit_m"
        case "memoryUtilization":
            if not isinstance(value, int):
                return "cpuUtilization:not_an_integer"
            else:
                if value < 1:
                    return "cpuUtilization:must_be_greater_than_1"
                if value > 100:
                    return "cpuUtilization:must_be_smaller_than_100"
        case "memoryAverageUtilization":
            if not isinstance(value, str):
                return "memoryAverageUtilization:not_a_valid_string"
            else:
                if value[-1] != "i" or value[-2] not in ("E","P","T","G","M","K"):
                    return "memoryAverageUtilization:must_end_with_valid_unit_(Ki,Mi,Gi,Ti,Pi,Ei)"
    return "None"





@tool('commit_changes', description="Calling this function commits all changes in the buffer to the cluster." \
                        "It also clears the buffer after it is done." \
                        "Call this function only after being sure no more changes are necessary as this will end the current session.", return_direct=True)
def commit_changes():
    
    pass



@tool('clear_changes', description="Empties the buffer of any un-commited changes without commiting them. Returns 'Emptied Buffer' once done", return_direct=False)
def clear_changes()->str:
    global changedict
    changedict = {}
    return "Emptied buffer"


