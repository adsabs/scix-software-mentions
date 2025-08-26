# main demo code of harvesting solr for highlights of software mentions

# local imports
from harvest_highlights import harvest_highlights

# part 1 - load software json, for each entry harvest software highlights, write to json

import json
import pandas as pd
import math

with open('CIG_software_list.json', encoding='utf-8') as f:
    data = json.load(f)
software_df = pd.DataFrame(data)

# go line by line

# Collect results in a list
results_table = []
for index, l in software_df.iterrows():
    # print(index, l)
    software = l['software short name']
    keyword = l['disambiguation keyword']
    prefix = l['query prefix']
    # the other parts of the query with leading and trailing spaces removed
    q = pd.Series()
    q['software long name'] = l['software long name']
    q['software old long name'] = l['software old long name']
    q['software URL'] = l['software URL']
    q['software DOI'] = l['software DOI']
    q = q.str.strip()
    # Convert empty strings to NaN
    q[q == ''] = pd.NA

    print('working on software:', software)

    # to search in full text, first concatenate while removing the nans
    if isinstance(keyword,str):
        if len(keyword) > 0 and len(''.join(q.dropna())) > 0:
            query_string = f"full:(({prefix}\"{software}\" AND {keyword}) OR \"{'\" OR \"'.join(q.dropna())}\")"
        elif len(keyword) > 0:
            query_string = f"full:({prefix}\"{software}\" AND {keyword})"
        elif len(''.join(q.dropna())) > 0:
            query_string = f"full:({prefix}\"{software}\" OR \"{'\" OR \"'.join(q.dropna())}\")"
        else:
            query_string = f"full:({prefix}\"{software}\")"
    elif math.isnan(keyword):
        query_string = f"full:({prefix}\"{software}\")"
    else:
        print('disambiguation keyword: ',str(keyword),' for software ',str(software),' is not recognized; query skipped')
        continue

    print(query_string)
    match_count = harvest_highlights(query_string,"./data/" + software.replace(' ', '_') + '.json')
    results_table.append({"software": software, "matches": match_count})

# Print results as a table after all queries
if results_table:
    results_df = pd.DataFrame(results_table)
    print("\nSummary Table:")
    print(results_df.to_string(index=False))
    results_df.to_csv('software_mentions_summary.csv', index=False)
