from configparser import ConfigParser
import json
from langchain.tools import tool
from cluster.handleautoscalerchanges import apply_autoscaling_changes



changebuffer = {}
namearray = ["minReplicas","maxReplicas","cpuUtilization","cpuAverageUtilization","memoryUtilization","memoryAverageUtilization"]

@tool('collect_changes',return_direct=False)
def collect_changes(deployment_name:str, change_dictionary:dict, reason:str)->str:
    """
    Collects planned changes to the autoscaler of a specific deployment and stores it inside a buffer.
    All changes will only be applied once commit_changes() is called.
    
    Args:
        deployment_name: The name of the deployment whichs autoscaler should be changed
        change_dictionary: A dictionary following the format {{'minReplicas':a,'maxReplicas':b,'cpuUtilization':c,'cpuAverageUtilization':'d','memoryUtilization':e,'memoryAverageUtilization':'f'}}
        reason: A concise reason for why these changes are necessary

    Rules for change_dictionary:
        All entries have to be provided, if a value does not need changing give it the value -1.
        In case the value is not -1, following rules apply to the different entries:
            minReplicas: value > 0
            maxReplicas: value < minReplicas
            cpu-/memory-Utilization: 0 < value < 100
            cpu-AverageUtilization: value ends "m" (millicore)
            memory-AverageUtilization: value ends in one of (Ki,Mi,Gi,Ti,Pi,Ei)
    
    Returns:
        "Ok" if everything was good and the changes have been buffered
        "SyntaxError" if change_dictionary did not follow proper Syntax
        "ValueError:field:reason" if any field inside the dictionary had a wrong Type or invalid Value
    """
    global changebuffer
    global namearray
    try:
        json.dumps(change_dictionary)
    except ValueError:
        return "SyntaxError"

    returnmessage = "Ok"
    for name in namearray:
        founderror = validate_change(name, change_dictionary.get(name))
        if founderror != "None":
            returnmessage = "ValueError:"+founderror
            return returnmessage

    print(str(deployment_name) + ":" + str(change_dictionary) + " for " + reason)
    changebuffer[deployment_name] = {"changes":change_dictionary, "reason":reason}
    return returnmessage



def validate_change(fieldname, value) -> str:
    if value != -1:
        match fieldname:
            case "minReplicas":
                if not isinstance(value, int):
                    return "minReplicas:not_an_integer"
                else:
                    if value < 1:
                        return "minReplicas:must_be_bigger_than_0"
            case "maxReplicas":
                if not isinstance(value, int):
                                return "minReplicas:not_an_integer"
                else:
                    parser = ConfigParser()
                    parser.read("config.ini")
                    section = "cluster"
                    maxreplicalimit = parser.get(section, "maxreplicalimit")
                    if value > int(maxreplicalimit):
                        return "maxReplicas:must_be_smaller_than_hard_limit_of_"+str(maxreplicalimit)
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





@tool('commit_changes', return_direct=True)
def commit_changes():
    """
    Calling this function commits all changes in the buffer to the cluster.
    It also clears the buffer after it is done.
    Call this function only after being sure no more changes are necessary as this will end the current session.
    """
    global changebuffer
    print("agent called 'commit_changes()'")
    apply_autoscaling_changes(changebuffer)
    clear_change_buffer()



@tool('clear_buffer', return_direct=False)
def clear_buffer()->str:
    """
    Empties the buffer of any un-commited changes without commiting them. Returns 'Emptied Buffer' once done
    """
    clear_change_buffer()
    print("agent called 'clear_buffer()'")
    return "Emptied buffer"


def clear_change_buffer():
    global changebuffer
    changebuffer = {}