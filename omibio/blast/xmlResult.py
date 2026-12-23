import xml.etree.ElementTree as ET
from pathlib import Path


class XMLResult:
    """Stores BLAST results."""
    DefaultHitElementList = [
        "num", "id", "accession", "sciname", "title", "hsps"
    ]
    DefaultHspElementList = [
        "num", "bit-score", "score", "evalue", "identity",
        "query_from", "query_to", "query_strand",
        "hit_from", "hit_to", "hit_strand", "align_len"
    ]

    def __init__(self, text: str):
        self.text = text

        self.root = ET.fromstring(text)
        self.search = self.root.find(".//{*}Search")
        self.id = self.search.findtext("./{*}query-id")

        self._hits: list[dict] = self.parse()

    @property
    def hits(self) -> list[dict]:
        if not self._hits:
            self.parse()
        return self._hits

    @property
    def hit_num(self) -> int:
        return len(self.hits)

    def parse(
        self,
        hit_element_list: list[str] = DefaultHitElementList,
        hsp_element_list: list[str] = DefaultHspElementList,
    ) -> list[dict]:
        hits = []
        for hit_element in self.search.findall("./{*}hits/{*}Hit"):
            hit = {}
            hit_descr = hit_element.find("./{*}description/{*}HitDescr")

            for desired_element in hit_element_list:

                if desired_element == "hsps":
                    hsps = []
                    for hsp_element in hit_element.findall("./{*}hsps/{*}Hsp"):
                        hsp = {}
                        for desired_hsp_element in hsp_element_list:
                            hsp[desired_hsp_element] = hsp_element.findtext(
                                "./{*}"+desired_hsp_element.replace("_", "-")
                            )
                        hsps.append(hsp)
                    hit["hsps"] = hsps
                    continue

                element_name = desired_element.replace("_", "-")
                if element := hit_element.findtext("./{*}"+element_name):
                    hit[desired_element] = element
                elif element := hit_descr.findtext("./{*}"+element_name):
                    hit[desired_element] = element

                else:
                    hit[desired_element] = None

            hits.append(hit)

        self._hits = hits
        return hits

    def hits_to_json(self, path: Path | str) -> None:
        import json

        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.hits, f, ensure_ascii=False, indent=4)

    def __len__(self) -> int:
        return self.hit_num()

    def __iter__(self):
        for hit in self.hits:
            yield hit
