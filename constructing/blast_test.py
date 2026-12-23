from omibio.blast import put_blast
from omibio.io import read_fasta


def main():
    seq = read_fasta(
        r"/home/kaiwen/omiBioKit/examples"
        r"/data/e_coli_c600_fragment.fasta"
    ).seqs[0][0:1000]
    put_blast(seq).query({"indicate": True}).hits_to_json(
        r"/home/kaiwen/omiBioKit/constructing/blast/result.json"
    )


if __name__ == "__main__":
    main()
