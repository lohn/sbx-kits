"""Prepare a public Docker Hub repository or sync a released kit's README."""

import argparse
import json
import os
import re
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from release import run


def request(method, path, token=None, data=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = Request(
        f"https://hub.docker.com/v2/{path}",
        method=method,
        headers=headers,
        data=json.dumps(data).encode() if data else None,
    )
    with urlopen(req, timeout=30) as response:
        return json.loads(response.read() or "{}")


def metadata(path):
    kit = path.parent.name
    descriptor = json.loads(run("yq", "-o=json", ".", path))
    source = descriptor["sourceUrl"]
    readme = path.with_name("README.md").read_text()
    # Resolve links to sibling kits and the tag guide outside GitHub.
    readme = readme.replace("](../README.md#", f"]({source}#")
    readme = re.sub(r"\]\(\.\./([a-z0-9-]+)/\)", rf"]({source}/tree/main/\1)", readme)
    # Docker Hub renders line breaks inside a paragraph, so keep badges on one line.
    readme = re.sub(r"(?m)^(\[!\[[^\n]*\)\]\([^)\n]*\))\n(?=\[!\[)", r"\1 ", readme)
    overview = f"{readme.rstrip()}\n\n[View lohn/sbx-kits on GitHub]({source})\n"
    description = descriptor["description"]
    if len(description.encode()) > 100 or len(overview.encode()) > 25000:
        raise ValueError(f"{kit} exceeds Docker Hub's description or overview limit")
    return {"description": description, "full_description": overview}


def public_repo(namespace, token, name):
    repo = request("GET", f"namespaces/{namespace}/repositories/{name}", token)
    if repo["is_private"]:
        raise ValueError(f"Expected a public repository at {namespace}/{name}")
    return repo


def prepare(namespace, token, kit):
    name = f"sbx-kit-{kit}"
    try:
        public_repo(namespace, token, name)
    except HTTPError as error:
        error.close()
        if error.code != 404:
            raise
        print(f"Creating {namespace}/{name}")
        request(
            "POST",
            f"namespaces/{namespace}/repositories",
            token,
            {"namespace": namespace, "name": name, "is_private": False},
        )


def sync(namespace, token, kit, fields):
    name = f"sbx-kit-{kit}"
    repo = public_repo(namespace, token, name)
    if any(repo.get(key) != value for key, value in fields.items()):
        print(f"Updating {namespace}/{name}")
        request("PATCH", f"repositories/{namespace}/{name}", token, fields)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["prepare", "sync"])
    parser.add_argument("kit")
    args = parser.parse_args()
    namespace = os.environ["DOCKERHUB_USERNAME"]
    token = request(
        "POST",
        "auth/token",
        data={
            "identifier": namespace,
            "secret": os.environ["DOCKERHUB_TOKEN"],
        },
    )["access_token"]
    if args.command == "prepare":
        prepare(namespace, token, args.kit)
    else:
        path = Path(args.kit, f"{args.kit}-mixin.yaml")
        sync(namespace, token, args.kit, metadata(path))


if __name__ == "__main__":
    main()
