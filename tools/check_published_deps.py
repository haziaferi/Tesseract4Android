"""Check SPEC.md R16 on what publishToMavenLocal wrote.

The POM and the Gradle .module of both variants must list
androidx.annotation:annotation:1.3.0 as their only dependency, at any scope.

Usage: python3 tools/check_published_deps.py [maven-repository]
The repository defaults to ~/.m2/repository; the version is read from gradle.properties.
"""
import json
import os
import sys
import xml.etree.ElementTree as ET

ALLOWED = {("androidx.annotation", "annotation", "1.3.0")}
ARTIFACTS = ["tesseract4android", "tesseract4android-openmp"]
POM_NS = {"m": "http://maven.apache.org/POM/4.0.0"}


def version():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, "gradle.properties"), encoding="utf-8") as f:
        for line in f:
            key, sep, value = line.strip().partition("=")
            if sep and key.strip() == "tesseract4AndroidVersion":
                return value.strip()
    sys.exit("tesseract4AndroidVersion not found in gradle.properties")


def pom_deps(path):
    deps = set()
    for d in ET.parse(path).getroot().iterfind("m:dependencies/m:dependency", POM_NS):
        deps.add(tuple(d.findtext("m:" + t, default="", namespaces=POM_NS)
                       for t in ("groupId", "artifactId", "version")))
    return deps


def module_deps(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    deps = set()
    for variant in data.get("variants", []):
        for d in variant.get("dependencies", []):
            deps.add((d.get("group"), d.get("module"), d.get("version", {}).get("requires")))
    return deps


def main():
    repo = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/.m2/repository")
    ver = version()
    failed = False
    for artifact in ARTIFACTS:
        base = os.path.join(repo, "cz", "adaptech", artifact, ver, "%s-%s" % (artifact, ver))
        for ext, read in ((".pom", pom_deps), (".module", module_deps)):
            path = base + ext
            if not os.path.exists(path):
                print("MISSING %s" % path)
                failed = True
                continue
            deps = read(path)
            ok = deps == ALLOWED
            failed |= not ok
            print("%s %s%s: %s" % ("OK  " if ok else "FAIL", artifact, ext,
                                   ", ".join(":".join(map(str, d)) for d in sorted(deps)) or "none"))
    if failed:
        sys.exit("SPEC.md R16: the only published dependency must be androidx.annotation:annotation:1.3.0")


if __name__ == "__main__":
    main()
