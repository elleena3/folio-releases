"""Publish verified Windows assets from an authorized release-staging branch."""

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import zipfile


REPO = "elleena3/folio-releases"


def gh(*args, check=True):
    return subprocess.run(["gh", *args], check=check, text=True, capture_output=True)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_assets(tag):
    version = tag.removeprefix("v")
    staging = Path("release-assets")
    installer = staging / "Folio-Setup.exe"
    manifest = staging / "releases.win-x64.json"
    package = staging / f"FolioDesktop-{version}-win-x64-full.nupkg"
    asset, = json.loads(manifest.read_bytes())["Assets"]
    if (asset["PackageId"], asset["Version"], asset["Type"], asset["FileName"]) != (
        "FolioDesktop", version, "Full", package.name
    ):
        raise ValueError("The Windows update manifest does not match this release.")
    if asset["Size"] != package.stat().st_size or asset["SHA256"].lower() != digest(package):
        raise ValueError("The update package does not match the manifest checksum.")
    if package.read_bytes() not in installer.read_bytes():
        raise ValueError("Setup does not contain the exact Windows update package.")
    # The installer holds an LGPL video converter, so its source is released beside it.
    source = staging / "Legacy-video-source.zip"
    with zipfile.ZipFile(source) as archive:
        members = archive.namelist()
    for needed in (r"ffmpeg-[0-9.]+\.tar\.xz", r"libvpx-[0-9.]+\.tar\.gz", r"opus-[0-9.]+\.tar\.gz",
                   r"build_legacy_video\.sh"):
        if not any(re.fullmatch(needed, name) for name in members):
            raise ValueError("The video converter source is incomplete.")
    return [installer, manifest, package, source]


def release_info(tag):
    result = gh("release", "view", tag, "--repo", REPO,
                "--json", "apiUrl,isDraft,isPrerelease,url", check=False)
    if not result.returncode:
        return json.loads(result.stdout)
    if "release not found" not in result.stderr.lower():
        raise RuntimeError(result.stderr.strip())
    return None


def validate_uploaded(release, paths, complete):
    endpoint = release["apiUrl"].removeprefix("https://api.github.com/")
    if not re.fullmatch(rf"repos/{re.escape(REPO)}/releases/[0-9]+", endpoint):
        raise ValueError("The release API URL does not belong to the Folio repository.")
    response = gh("api", f"{endpoint}/assets")
    uploaded = {asset["name"]: asset for asset in json.loads(response.stdout)}
    expected = {path.name for path in paths}
    if set(uploaded) - expected or (complete and set(uploaded) != expected):
        raise ValueError("The release has an unexpected list of assets.")
    for path in paths:
        if path.name in uploaded:
            asset = uploaded[path.name]
            if (asset["state"] != "uploaded" or asset["size"] != path.stat().st_size
                    or asset.get("digest") != f"sha256:{digest(path)}"):
                raise ValueError(f"The uploaded asset differs from {path.name}.")
    return [path for path in paths if path.name not in uploaded]


def main():
    branch = os.environ["GITHUB_REF_NAME"]
    if os.environ["GITHUB_REPOSITORY"] != REPO or not re.fullmatch(
        r"release-staging/v[0-9]+\.[0-9]+\.[0-9]+", branch
    ):
        raise ValueError("The workflow only publishes a versioned Folio staging branch.")
    tag = branch.split("/", 1)[1]
    assets = check_assets(tag)
    release = release_info(tag)
    if release is None:
        gh("release", "create", tag, "--repo", REPO, "--target", "main", "--draft",
           "--title", f"Folio {tag[1:]} · Windows x64", "--notes",
           "Windows x64 설치 파일은 Folio-Setup.exe입니다. 설치된 Folio는 새 버전을 자동으로 확인합니다. "
           "Legacy-video-source.zip은 함께 설치되는 동영상 변환 도구의 원본 소스이며, 설치에는 필요하지 않습니다.")
        release = release_info(tag)

    if release["isPrerelease"]:
        raise ValueError("This workflow expects a stable release.")
    missing = validate_uploaded(release, assets, complete=not release["isDraft"])
    if missing:
        gh("release", "upload", tag, "--repo", REPO, *(str(path) for path in missing))
    validate_uploaded(release, assets, complete=True)
    if release["isDraft"]:
        gh("release", "edit", tag, "--repo", REPO, "--draft=false", "--latest")
    release = release_info(tag)
    if release["isDraft"]:
        raise RuntimeError("The release remained a draft.")
    print(release["url"])

    ref = f"repos/{REPO}/git/ref/heads/{branch}"
    if json.loads(gh("api", ref).stdout)["object"]["sha"] == os.environ["GITHUB_SHA"]:
        gh("api", "--method", "DELETE", f"repos/{REPO}/git/refs/heads/{branch}")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.stderr.strip()) from error
