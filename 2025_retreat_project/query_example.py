import requests
from urllib.parse import urlencode, quote_plus

#from adsputils import load_config
with open('local_config_jarmak.py') as f:
    token = f.readline()

#config = load_config('.')

# accented letters, special characters, and spaces need to be encoded
QUERY_PARAMS = {
    "q": "full:ASPECT",  # Placeholder for the query
    "fl": ("abstract,ack,aff,aff_id,alternate_bibcode,alternate_title,arxiv_class,"
           "author,author_count,author_norm,bibcode,bibgroup,bibstem,citation,"
           "citation_count,cite_read_boost,classic_factor,comment,copyright,data,"
           "database,date,doctype,doi,eid,entdate,entry_date,esources,facility,"
           "first_author,first_author_norm,grant,grant_agencies,grant_id,id,"
           "identifier,indexstamp,inst,isbn,issn,issue,keyword,keyword_norm,"
           "keyword_schema,lang,links_data,nedid,nedtype,orcid_pub,orcid_other,"
           "orcid_user,page,page_count,page_range,property,pub,pub_raw,pubdate,"
           "pubnote,read_count,reference,simbid,title,vizier,volume,year"),
    "hl": "true",
    "hl.fl": ("body,abstract,ack,title"),
    "hl.snippets": 4,
    "hl.fragsize": 100,
    "rows": 10,
    "sort": "score desc",  # Sort by date to get recent papers more likely to have ORCID
}

encoded_query = urlencode(QUERY_PARAMS)
print(encoded_query)

results = requests.get("https://api.adsabs.harvard.edu/v1/search/query?{}".format(encoded_query),
                       headers={'Authorization': 'Bearer ' + token})

# format the response in a nicely readable format
papers = results.json()

print(papers['highlighting'])
