from urllib.parse import urlencode
import requests

# requires local_config in same directory
with open('local_config_jarmak.py') as f:
    token = f.readline()

def query_solr(query_params):
    '''
    :param query_params:
    :return: results
    '''

    encoded_query = urlencode(query_params)
    results = requests.get("https://api.adsabs.harvard.edu/v1/search/query?{}".format(encoded_query),
                       headers={'Authorization': 'Bearer ' + token})

    return results