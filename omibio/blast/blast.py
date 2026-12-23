from omibio.blast.xmlResult import XMLResult
from typing import Literal
import re
import requests
import time


class BlastError(Exception):
    pass


class Blast:
    URL = "https://blast.ncbi.nlm.nih.gov/Blast.cgi"
    Programs = Literal["blastn", "blastp", "blastx"]
    Database = Literal["nt", "nr"]
    Status = Literal[
        "WAITING", "FAILED", "UNKNOWN", "READY"
    ]

    def __init__(
        self,
        rid: str,
        task_params: dict,
    ):
        self.rid = rid
        self.task_params = task_params

        self._result: XMLResult = None

    @property
    def result(self) -> XMLResult:
        if not self._result:
            raise ValueError(
                f"Result not found. Current task status: {self.status}"
            )
        return self._result

    @property
    def status(self) -> Status:
        if not self.rid:
            raise ValueError("No rid.")
        params = {
            "CMD": "Get",
            "RID": self.rid,
            "FORMAT_OBJECT": "SearchInfo"
        }

        response = requests.get(
            self.URL,
            params=params,
            timeout=30
        )
        response.raise_for_status()
        match: re.Match = re.search(
            r"STATUS\s*=\s*(\S+)", response.text, flags=re.I
        )
        if not match:
            raise BlastError("Status not found.")

        return match.group(1)

    @staticmethod
    def sleep(t) -> None:
        time.sleep(t)

    def check_status(self) -> bool:
        status = self.status
        if status == "READY":
            return True
        elif status == "WAITING":
            return False
        else:
            raise BlastError(
                f"Abnormal status: {status}"
            )

    def wait(
        self, interval: int = 5,
        timeout: int = 300,
        indicate: bool = False,
        throw_timeout: bool = False
    ) -> bool:
        start = time.monotonic()
        count = 0

        while time.monotonic() - start < timeout:
            if self.check_status():
                return self
            if indicate:
                from_start = time.monotonic() - start
                print(
                    f"Interval {count}, "
                    f"{(from_start):.1f} second(s) from start, "
                    f"{(timeout - from_start):.1f} second(s) untill timeout"
                )
                count += 1
            self.sleep(interval)
        if throw_timeout:
            raise TimeoutError("BLAST task timed out")
        return None

    def fetch_result(
        self,
        format: str = "XML2_S",
        as_text: bool = False
    ) -> XMLResult:
        params = {
            "CMD": "Get",
            "RID": self.rid,
            "FORMAT_TYPE": format
        }
        response = requests.get(
            self.URL,
            params=params,
            timeout=60
        )
        response.raise_for_status()
        result = XMLResult(response.text)
        self._result = result
        return response.text if as_text else result

    def query(
        self,
        wait_args: dict | tuple = "default",
        fetch_result_args: dict | tuple = "default",
    ) -> XMLResult | None:
        if wait_args == "default":
            ready = self.wait(throw_timeout=True)
        elif isinstance(wait_args, tuple):
            ready = self.wait(*wait_args)
        elif isinstance(wait_args, dict):
            ready = self.wait(**wait_args)
        else:
            raise TypeError(
                "query() argument 'wait_args' must be "
                "dict or tuple, not " + type(wait_args).__name__
            )
        if ready:
            if fetch_result_args == "default":
                return self.fetch_result()
            elif isinstance(fetch_result_args, tuple):
                return self.fetch_result(*fetch_result_args)
            elif isinstance(fetch_result_args, dict):
                return self.fetch_result(**fetch_result_args)
            else:
                raise TypeError(
                    "query() argument 'fetch_result_args' must be "
                    "dict or tuple, not " + type(fetch_result_args).__name__
                )
        return None


def main():
    from putBlast import put_blast
    from omibio.sequence import random_seq
    seq = random_seq(300)
    put_blast(seq, max_hits=3).query().hits_to_json(
        "constructing/blast/result.json"
    )
    print("constructing/blast/result.json")


if __name__ == "__main__":
    main()
