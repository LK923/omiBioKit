from omibio.blast.blast import Blast, BlastError
from omibio.sequence import Sequence
import requests
import re
import warnings


def put_blast(
    seq: Sequence | str,
    program: Blast.Programs = "blastn",
    database: Blast.Database = "nt",
    max_hits: int = 5,
    email: str = None
) -> Blast:
    if not isinstance(seq, (Sequence, str)):
        raise TypeError(
            "put_blast() argument 'seq' must be Sequence or str, not "
            + type(seq).__name__
        )
    params = {
        "CMD": "Put",
        "PROGRAM": program,
        "DATABASE": database,
        "QUERY": str(seq),
        "HITLIST_SIZE": max_hits,
        "FORMAT_TYPE": "XML2_S",
        "TOOL": "omiBioKit"
    }
    if email:
        params["EMAIL"] = email
    return put_blast_w_params(params)


def put_blast_w_params(params: dict,) -> Blast:
    warnings.warn(
        "\033[38;5;208m"
        "Warning: you are using a feature that is under construction: "
        "omibio.Blast. Please report to the author about any issues "
        "(see github repository.)"
        "\033[0m"
    )
    if not isinstance(params, dict):
        raise TypeError(
            "put_blast_w_params() argument 'params' must be Sequence or str, "
            "not " + type(params).__name__
        )
    response = requests.post(
        Blast.URL,
        data=params,
        timeout=30
    )
    response.raise_for_status()
    match: re.Match = re.search(
        r"RID\s*=\s*(\S+)", response.text
    )
    if not match:
        raise BlastError("Failed to retrieve RID.")
    rid: str = match.group(1)

    return Blast(rid, params)
