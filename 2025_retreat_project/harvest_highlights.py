import json
import csv
from query_solr import query_solr

def harvest_highlights(query_string, save_path = None, max_num_queries = 100, max_num_rows = 100):
    '''
    given a query, harvests solr for it, and saves the highlights locally
    list_of_software_synonyms: list of strings that correspond to software short name, software long name, software old long name, software URL, software DOI, paper DOI
    save_path: string telling us where to save the json with the highlights
    max_num_queries: int that determines how many queries can be run (optional, no limit)
    max_num_rows: int that determines how many rows to retrieve in one query (optional, maximum 2000)
    if called without a save_path, prints out the number of matches to the query and exits (not an efficient way to obtain this number!)
    :return: None
    '''

    if save_path is None:
        # construct query params
        QUERY_PARAMS = {
            "q": query_string,
            # Placeholder for the query
            "fl": ("author,title,pubyear,doi"),
            "hl": "false",
            "rows": 5,
            "start": 0,
            "sort": "score desc",  # Sort by relevance
        }
    else:
        # construct query params
        QUERY_PARAMS = {
            "q": query_string,
            # Placeholder for the query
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
            "rows": max_num_rows,
            "start": 0,
            "sort": "score desc",  # Sort by relevance
        }

    # make the first query
    try:
        print('harvesting the first page')
        results = query_solr(QUERY_PARAMS)
    except:
        raise Exception('solr query failed')

    results_json = results.json()

    # get the total number of responses
    total = results_json['response']['numFound']
    print('found '+ str(total) +' matches in SciX')

    # if save_path is not provided, return the count
    if save_path is None:
        return total

    # harvest highlights and save locally
    highlights = results_json['highlighting']
    # add in bibcodes and other info (relies on each doc id to be in the highlights dict)
    for d in results_json['response']['docs']:
        highlights[d['id']]['source'] = dict()
        highlights[d['id']]['source']['bibcode'] = d['bibcode']
        highlights[d['id']]['source']['title'] = d['title']
        highlights[d['id']]['source']['author'] = d['author']
        highlights[d['id']]['source']['pubdate'] = d['pubdate']
        highlights[d['id']]['source']['doctype'] = d['doctype']
        highlights[d['id']]['source']['property'] = d['property']
        if "doi" in d:
            highlights[d['id']]['source']['doi'] = d['doi']
        else:
            highlights[d['id']]['source']['doi'] = None
        if "grant" in d:
            highlights[d['id']]['source']['grant'] = d['grant']
        else:
            highlights[d['id']]['source']['grant'] = None

    # start harvesting all the pages
    start = 1
    # go page by page
    while (start<max_num_queries and start*QUERY_PARAMS['rows']<total):
        # update the query params
        QUERY_PARAMS['start']=start

        # make the next query
        try:
            print('harvesting the next page:', start)
            results = query_solr(QUERY_PARAMS)
        except:
            raise Exception('solr query failed')

        results_json = results.json()

        # harvest highlights and save locally
        for k,v in results_json['highlighting'].items():
            highlights[k]=v

        for d in results_json['response']['docs']:
            highlights[d['id']]['source'] = dict()
            highlights[d['id']]['source']['bibcode'] = d['bibcode']
            highlights[d['id']]['source']['title'] = d['title']
            highlights[d['id']]['source']['author'] = d['author']
            highlights[d['id']]['source']['pubdate'] = d['pubdate']
            highlights[d['id']]['source']['doctype'] = d['doctype']
            highlights[d['id']]['source']['property'] = d['property']
            if "doi" in d:
                highlights[d['id']]['source']['doi'] = d['doi']
            else:
                highlights[d['id']]['source']['doi'] = None
            if "grant" in d:
                highlights[d['id']]['source']['grant'] = d['grant']
            else:
                highlights[d['id']]['source']['grant'] = None

        # increment start and update query params
        start+=1

    with open(save_path, "w") as json_file:
        json.dump(highlights, json_file, indent=4)

    header = 'license,location,bibcode,scixid,doi,pubdate,source,number,text,software,version,ID,curation_label'
    #with open(save_path, "w", newline='') as file:
    #    writer = csv.DictWriter(file, fieldnames=["license", "bibcode", "source", "number", "text", "software", "version", "ID", "curation_label"])
    #    writer.writeheader(header)
    #    writer.writerows(highlights)

