"""Serial / multi-process / crash recovery checks on exact R campaign output.
Run with python bench/restart.py from stage3. Uses a temporary work directory.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import hashlib
import json
import os
import subprocess

def sha(data):
    return hashlib.sha256(data).hexdigest()

def make_plan():
    jobs = []
    for law in ("lognormal", "exponential", "mirror", "tied"):
        for n in (50, 100, 500, 1000):
            for rep in range(1, 5):
                key = f"31071963/bench3/{law}/{n}/{rep}"
                seed = 1 + int(sha(key.encode())[:12], 16) % 2147483646
                jobs.append([len(jobs), seed, n, law])
    assert len(set(row[1] for row in jobs)) == len(jobs)
    return [jobs[i:i+16] for i in range(0,len(jobs),16)]

def manifest(jobs):
    files = [Path("bench/chunk.R"), Path(__file__), Path("../stage2/mti.R")]
    files += sorted(p for p in Path("engine").iterdir()
                    if p.suffix in {".R",".cpp",".h",".so",".sh"})
    labels = [[p.name, sha(p.read_bytes())] for p in files]
    labels += [subprocess.check_output(["Rscript","--vanilla","-e",
              'cat(R.version.string,as.character(packageVersion("gmp")))']).decode()]
    return sha(json.dumps([jobs,labels],sort_keys=True).encode())

def run_part(directory, i, rows):
    final = directory / f"{i}.csv"
    stamp = final.with_suffix(".sha256")
    if final.exists() and stamp.exists() and sha(final.read_bytes())==stamp.read_text():
        return "reused"
    source = final.with_suffix(".job")
    with source.open("w",newline="") as stream:
        w = csv.writer(stream)
        w.writerow(["id","seed","n","law"])
        w.writerows(rows)
    temp = final.with_suffix(".part")
    subprocess.run(["Rscript","--vanilla","bench/chunk.R",str(source),str(temp)],check=True)
    data = list(csv.DictReader(temp.read_text().splitlines()))
    assert [(int(r["id"]),r["method"]) for r in data] == [
        (row[0],m) for row in rows for m in ("common","ordinary","plugin")]
    temp.replace(final)
    pending = final.with_suffix(".pending")
    pending.write_text(sha(final.read_bytes()))
    pending.replace(stamp)
    return "computed"

def launch(directory,jobs,digest,workers):
    directory.mkdir(exist_ok=True)
    marker = directory / "manifest"
    if marker.exists() and marker.read_text()!=digest:
        raise ValueError("changed job or software")
    marker.write_text(digest)
    with ThreadPoolExecutor(workers) as pool:
        states = list(pool.map(lambda i: run_part(directory,i,jobs[i]),range(len(jobs))))
    chunks = [(directory / f"{i}.csv").read_bytes() for i in range(len(jobs))]
    return states, sha(b"".join(chunks))

def main():
    jobs = make_plan()
    digest = manifest(jobs)
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        checks = []
        for case in ("serial","parallel","resumed"):
            d = root / case
            if case=="resumed":
                d.mkdir()
                (d/"manifest").write_text(digest)
                assert run_part(d,0,jobs[0])=="computed"
                assert run_part(d,1,jobs[1])=="computed"
                # Simulate corruption after a commit plus an interrupted temporary write.
                (d/"1.csv").write_bytes(b"bad")
                child = subprocess.run(["python3","-c",
                    "import os,sys; f=open(sys.argv[1],'wb'); f.write(b'partial'); f.flush(); os._exit(75)",
                    str(d/"2.part")],check=False)
                assert child.returncode==75 and (d/"2.part").read_bytes()==b"partial"
                try:
                    launch(d,jobs,"mismatch",1)
                except ValueError:
                    pass
                else:
                    raise AssertionError("Accepted a mismatched manifest")
            workers = 1 if case=="serial" else 2
            states, signature = launch(d,jobs,digest,workers)
            assert states.count("reused")==int(case=="resumed")
            checks.append(signature)
            print(case,workers,states,signature)
        assert len(set(checks))==1
        print("64 inputs and 192 fits, manifest mismatch rejected.")
if __name__=="__main__":
    main()
