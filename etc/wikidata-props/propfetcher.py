from dictquery import DictQuery
from loguru import logger
from math import ceil
from operator import itemgetter
from pathlib import Path
from wikidatatypes import TYPES
import json
import os
import requests
import sys

ENDPOINT = "https://www.wikidata.org/w/api.php"
HEADERS = {
    "User-Agent" : "Propbrowse scraper/1.0 (https://hay.toolforge.org/propbrowse/;hay@haykranen.nl)"
}
PROP_NAMESPACE = 120
QUERY_LIMIT = 50

class PropFetcher:
    def __init__(self):
        pass

    def fetch(self, path: Path):
        props = []

        logger.debug("Getting all property ids")
        propids = self._get_all_prop_ids()

        maxrange = ceil( len(propids) / float(QUERY_LIMIT) )

        for index in range(0, int(maxrange)):
            realindex = index * QUERY_LIMIT
            ids = propids[realindex:realindex + QUERY_LIMIT]

            for p in self._get_prop_info(ids):
                props.append(self._parseprop(p))

        # Sort by label
        props = sorted(props, key = itemgetter("label"))

        logger.debug(f"Saving to {path}")

        with open(path, "w") as jsonprops:
            jsonprops.write(json.dumps(props))

    def _get_all_prop_ids(self):
        allprops = []

        cont = None

        while True:
            data = self._get_prop_ids(cont)

            for page in data["query"]["allpages"]:
                allprops.append(page["title"].replace("Property:", ""))

            if "continue" in data:
                cont = data["continue"]["apcontinue"]
            else:
                break

        return allprops

    def _get_prop_ids(self, cont = None):
        logger.debug("get_prop_ids %s" % cont)

        params = {
            "action" : "query",
            "aplimit" : 500,
            "apnamespace" : PROP_NAMESPACE,
            "format" : "json",
            "list" : "allpages"
        }

        if cont:
            params["apcontinue"] = cont

        r = requests.get(
            ENDPOINT,
            params = params,
            headers = HEADERS
        )

        if not r.ok:
            raise Exception(f"Could not fetch data: {r.status_code} / {r.text}")

        return r.json()

    def _get_prop_info(self, ids):
        logger.debug("get_prop_info %s" % ",".join(ids))

        params = {
            "action" : "wbgetentities",
            "format" : "json",
            "ids" : "|".join(ids),
            "languagefallback" : 1,
            "languages" : "en",
            "props" : "info|aliases|labels|descriptions|claims|datatype"
        }

        r = requests.get(
            ENDPOINT,
            params = params,
            headers = HEADERS
        )

        if not r.ok:
            raise Exception(f"Could not fetch data: {r.status_code} / {r.text}")

        return list(r.json()["entities"].values())

    def _parseprop(self, item):
        prop = DictQuery(item)

        data = {
            "datatype" : prop.get("datatype"),
            "id" : prop["id"],
            "label" : prop.get("labels/en/value"),
            "description" : prop.get("descriptions/en/value"),
            "aliases" : [a["value"] for a in prop.get("aliases/en")]
        }

        example = prop.get("claims/P1855/mainsnak/datavalue/value/numeric-id")

        if isinstance(example, list) and example[0] != None:
            data["example"] = example

        types = prop.get("claims/P31/mainsnak/datavalue/value/numeric-id")

        if isinstance(types, list):
            data["types"] = [_f for _f in [TYPES.get("Q%s" % qid) for qid in types] if _f]

        return data

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("get-wikidata-props.py <json output path>")
    else:
        fetcher = PropFetcher()
        fetcher.fetch(Path(sys.argv[1]))