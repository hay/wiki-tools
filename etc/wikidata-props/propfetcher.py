from loguru import logger
from pathlib import Path
from wikidatatypes import TYPES
import json
import os
import requests
import sys
import time

ENDPOINT = "https://query-next.wikidata.org/sparql"
MAX_RETRIES = 5
QUERY_PATH = Path(__file__).parent / "props.rq"
RETRY_STATUSES = {429, 500, 502, 503, 504}
TIMEOUT = 90

# Optional extra contact info for the User-Agent, e.g. an email address
CONTACT = os.environ.get("PROPBROWSE_CONTACT")
USER_AGENT_INFO = "https://hay.toolforge.org/propbrowse/" + (f";{CONTACT}" if CONTACT else "")

HEADERS = {
    "Accept" : "application/sparql-results+json",
    "User-Agent" : f"Propbrowse scraper/1.0 ({USER_AGENT_INFO})"
}

# wikibase:propertyType URIs mapped to the datatype names the Action API uses
DATATYPES = {
    "CommonsMedia" : "commonsMedia",
    "ExternalId" : "external-id",
    "GeoShape" : "geo-shape",
    "GlobeCoordinate" : "globe-coordinate",
    "Math" : "math",
    "Monolingualtext" : "monolingualtext",
    "MusicalNotation" : "musical-notation",
    "Quantity" : "quantity",
    "String" : "string",
    "TabularData" : "tabular-data",
    "Time" : "time",
    "Url" : "url",
    "WikibaseEntitySchema" : "entity-schema",
    "WikibaseForm" : "wikibase-form",
    "WikibaseItem" : "wikibase-item",
    "WikibaseLexeme" : "wikibase-lexeme",
    "WikibaseProperty" : "wikibase-property",
    "WikibaseSense" : "wikibase-sense"
}

class PropFetcher:
    def fetch(self, path: Path) -> None:
        rows = self._query(QUERY_PATH.read_text())
        props = [self._parse_row(row) for row in rows]
        props.sort(key = lambda prop: ((prop["label"] or "").lower(), int(prop["id"][1:])))
        logger.info(f"Saving {len(props)} properties to {path}")
        tmp_path = path.with_suffix(path.suffix + ".tmp")
        tmp_path.write_text(json.dumps(props, ensure_ascii = False), encoding = "utf-8")
        tmp_path.replace(path)

    def _parse_datatype(self, uri: str) -> str:
        name = uri.rsplit("#", 1)[-1]

        if name not in DATATYPES:
            logger.warning(f"Unknown datatype {name}, passing it through as-is")

        return DATATYPES.get(name, name)

    def _parse_row(self, row: dict) -> dict:
        def value(key: str) -> str | None:
            return row[key]["value"] if key in row else None

        aliases = value("aliases")
        examples = value("examples")
        types = value("types")

        data = {
            "datatype" : self._parse_datatype(value("datatype")),
            "id" : value("id"),
            "label" : value("label"),
            "description" : value("description"),
            "aliases" : aliases.split("\t") if aliases else []
        }

        if examples:
            data["example"] = [int(qid) for qid in examples.split("|") if qid.isdigit()]

        if types:
            data["types"] = [TYPES[qid] for qid in types.split("|") if qid in TYPES]

        return data

    def _query(self, query: str) -> list[dict]:
        for attempt in range(1, MAX_RETRIES + 1):
            logger.debug(f"Querying {ENDPOINT} (attempt {attempt})")

            try:
                r = requests.post(
                    ENDPOINT,
                    data = { "query" : query },
                    headers = HEADERS,
                    timeout = TIMEOUT
                )
            except (requests.ConnectionError, requests.Timeout) as error:
                logger.warning(f"Request failed: {error}")
                self._wait(attempt, None)
                continue

            if r.ok:
                return r.json()["results"]["bindings"]

            if r.status_code not in RETRY_STATUSES:
                raise Exception(f"Could not fetch data: {r.status_code} / {r.text[:500]}")

            logger.warning(f"Got HTTP {r.status_code}")
            self._wait(attempt, r.headers.get("Retry-After"))

        raise Exception(f"Giving up after {MAX_RETRIES} attempts")

    def _wait(self, attempt: int, retry_after: str | None) -> None:
        # Retry-After can also be an HTTP date; fall back to exponential backoff then
        if retry_after and retry_after.isdigit():
            seconds = int(retry_after)
        else:
            seconds = 2 ** attempt

        logger.info(f"Waiting {seconds}s before retrying")
        time.sleep(seconds)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("propfetcher.py <json output path>")
    else:
        fetcher = PropFetcher()
        fetcher.fetch(Path(sys.argv[1]))