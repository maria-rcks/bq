"""Everything about dates, in every time zone of the machine and in written ones: OLD beside NEW.
jq_zones.py OLD NEW"""
import os, subprocess, sys, concurrent.futures as cf
OLD, NEW = sys.argv[1:3]; R = "/usr/share/zoneinfo"
Z = sorted(os.path.relpath(os.path.join(r, f), R) for r, _, fs in os.walk(R) for f in fs if open(os.path.join(r, f), "rb").read(4) == b"TZif")
Z = [z for z in Z if not z.startswith(("right/", "posix/"))] + ["", None, ":Europe/Berlin", R + "/Asia/Tokyo", "EST5EDT", "PST8PDT", "CET-1CEST", "EST5EDT,M3.2.0,M11.1.0", "NZST-12NZDT,M9.5.0,M4.1.0/3", "EST5", "UTC+3", "Foo/Bar", "<-03>3", "nonsense", "../../../etc/passwd"]
T = [y * 31556952 + k * 7889238 - 62167219200 + 86400 * 20 for y in range(1950, 2041) for k in range(4)] + [-3000000000, -2.5, -2, -1, 0, 0.5, 4000000000]
F = ["localtime", "localtime|mktime", 'strflocaltime("%Z")', 'strflocaltime("%s %H")', 'strftime("%Z %s")', 'strftime("%Y-%m-%dT%H:%M:%SZ %j %a %U")', "gmtime|mktime", "todate", 'gmtime|strflocaltime("%Z %c")', '(localtime|empty),(gmtime|strftime("%Z"))', 'strftime("%-s"),strftime("%EZ")', '"%Z" as $f|strftime($f)', 'strftime("%%Z %%s")', "gmtime|todate"]
def go(p, z, f):
    e = {"PATH": "/usr/bin:/bin", "HOME": "/x"}
    if z is not None: e["TZ"] = z
    q = subprocess.run(["jq", "-c", ".[]|" + f], executable=p, input=str(T).encode(), capture_output=True, env=e); return q.returncode, q.stdout, q.stderr
with cf.ThreadPoolExecutor(14) as x: bad = [j for j, same in zip([(z, f) for z in Z for f in F], x.map(lambda j: go(OLD, *j) == go(NEW, *j), [(z, f) for z in Z for f in F])) if not same]
print("zones", len(Z), "filters", len(F), "times", len(T), "different", len(bad), bad[:6]); sys.exit(bool(bad))
