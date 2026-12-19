"""Verify the reviewed Pages export. Optionally prepare one local Git commit without moving any branch."""
import argparse
import hashlib
import os
from pathlib import Path
import stat
import subprocess
import tempfile

APPROVED_TREE = "7ba1771b997f795edb18cfdc14ea18763590bb7a"
APPROVED = {
    ".nojekyll": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "404.html": "83bb43bc02f443d4a6adcfa9373620799c0c582d8ca49b534bdc15ac5767afbc",
    "CNAME": "23c9340067435a92784ffa0f5a7af470eb563a12e2dc53bcc29fb4f7eaaec31e",
    "about/index.html": "113537e25fba6986bd19d48495401b07b5af7d9c22ab01efae7b74e2d2858811",
    "assets/css/atlas-profile.css": "c0dd8ccd5cbff63f99b26be4d8ccb2110bd916dd79e9fdf452bb81a57d6207dc",
    "assets/css/atlas-publications.css": "9734db96af5985841e88cc8ad42d6067e811bb8dedb5049a78006a520b71ae5e",
    "assets/css/atlas-resources.css": "c0d1b869341d49de0a02f5264289fa06bc62da64926542e62a6b4ceb475e0ae4",
    "assets/css/atlas.css": "7da29c7d43627e23df6279c4cc1782e6cc1f366b765a474b0e6e42200a26ef94",
    "assets/img/zijun-long-snow.jpg": "26c12f5cd1db2bdd733253bd74aeb593ec6df86b8005edb79be0a7fe9c10f88b",
    "assets/js/atlas-plates.js": "99347b3db7e7cdea4beea349e01835eef35e474d1da03e2be5f11e8853ad69e8",
    "assets/js/atlas-publications.js": "869b90db00dc356bee9cf9d5ebf5093a84d11ae9015f49deb221d932fb9faaf1",
    "assets/js/atlas-theme.js": "afd539f696f6f0de2c94ff1e96422e1601ef572b5d9d1ab0bf15b832f39269ed",
    "assets/research/adafuse.jpg": "ecf33025727495c0d5f28327de7fb6291a5d05a9368ed7e77ca6a1ec26beae64",
    "assets/research/rad.jpg": "453d767172d6f918f98aa12628a4d0d66df86104635593d9339c606c9d8fbbfc",
    "assets/research/roboeye.jpg": "5b42b08584e5433bf40a70dde92d2c35f0323c92ae7c48b5f00ccb793bfd0166",
    "index.html": "287a859c0f9059da30185c38a81bf1f7819fd8cd26ccac678e26e4095cfc881d",
    "news/announcement_1/index.html": "4a5f04f5267091a857178b52e0b0f38dbf6f3dd8e3deffc5c15e902eb8511383",
    "news/announcement_2/index.html": "81435d18294f04fdb97659d3b81583a27bd036a185bc842ed093006c8a535284",
    "news/index.html": "c599bafce50f4b9517698669b2613df1cdec110fde2f344db611fb8e534e13ed",
    "news/publications_2026_11/index.html": "48b3529b638b476e7875503ade47f66ed69d718bc01e56138ae44cedf3c572a9",
    "news/research_update_2026/index.html": "77ab18a0e47b25de6dc75b2b65f23e71a829e3c79043bff0523df673eae182e6",
    "publications/index.html": "4084d73ab677cc8d0179fa0603a79933424a9fb8f8c0460376cebcd8005bb68a",
    "repositories/index.html": "2db4d1e9b541bc49811f681da72549f98f098ecd6df7c53cc06eea24635fb57a",
    "robots.txt": "c1cfe7b2613486913c4d4dd47858e030f333c68054a558b0785e081473d103a3",
    "sitemap.xml": "326d9a2708cb17dd7a5f36c0899a566d7de7ac52bb8f8f463bef16a0f2cf9ea5",
    "teaching/index.html": "f55e5c4dd258439ee681ecbadd27e869e02996952b5481d334f07a0dc67b0f8a"
}


def check(test, reason):
    if not test:
        raise ValueError(reason)


def git(repo, *args, data=None):
    env = dict(os.environ, GIT_ALLOW_PROTOCOL="", GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1", GIT_OPTIONAL_LOCKS="0")
    return subprocess.check_output(
        ["git", "-C", str(repo), "-c", "core.fsmonitor=false", *args], input=data, env=env,
    ).decode("utf-8").strip()


def verify(root, checkout=False):
    check(root.resolve(strict=True) == root and root.is_dir(), "Use a real site directory")
    if checkout:
        check(git(root, "rev-parse", "--show-toplevel") == str(root), "Not an independent checkout")
        check(git(root, "rev-parse", "HEAD^{tree}") == APPROVED_TREE, "Published Git tree differs")
    expected_dirs = {p for n in APPROVED for p in Path(n).parents}
    files = {}

    def visit(directory):
        for path in directory.iterdir():
            if checkout and directory == root and path.name == ".git":
                continue
            name = path.relative_to(root)
            info = path.lstat()
            if stat.S_ISDIR(info.st_mode):
                check(name in expected_dirs, "Unexpected directory")
                visit(path)
                continue
            check(str(name) in APPROVED and stat.S_ISREG(info.st_mode), "Unexpected file or link")
            check(info.st_nlink == 1 and not info.st_mode & 0o111 and info.st_size < 8 * 1024**2, "Unexpected file metadata")
            raw = path.read_bytes()
            check(hashlib.sha256(raw).hexdigest() == APPROVED[str(name)], f"Content changed in {name}")
            files[str(name)] = raw

    visit(root)
    check(files.keys() == APPROVED.keys(), "Missing approved files")
    return files


def prepare(repo, files, parent):
    check(git(repo, "symbolic-ref", "HEAD") == "refs/heads/master", "Run from master")
    check(git(repo, "rev-parse", "HEAD") == git(repo, "rev-parse", "refs/remotes/origin/master"), "Review current master")
    check(parent == git(repo, "rev-parse", "refs/remotes/origin/gh-pages^{commit}"), "Review the latest Pages head")
    check(git(repo, "rev-parse", parent + "^{tree}") != APPROVED_TREE, "Already published. No commit needed.")
    # Build from the verified bytes, never the user's index, a worktree, or a prior site tree.
    listing = []
    for name, raw in sorted(files.items()):
        oid = git(repo, "hash-object", "-w", "--stdin", data=raw)
        listing.append(f"100644 {oid}\t{name}\n")
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(tmp) / "index"), GIT_ALLOW_PROTOCOL="", GIT_NO_LAZY_FETCH="1")
        cmd = ["git", "-C", str(repo), "-c", "core.splitIndex=false", "-c", "core.fsmonitor=false"]
        subprocess.run(cmd + ["update-index", "--index-info"], input="".join(listing).encode(), env=env, check=True)
        tree = subprocess.check_output(cmd + ["write-tree"], env=env, text=True).strip()
    check(tree == APPROVED_TREE, "Git tree differs from the reviewed export")
    return git(repo, "commit-tree", tree, "-p", parent, "-m", "Publish the reviewed academic pages")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("site", type=Path)
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--published-checkout", action="store_true", help="Verify an independent checkout of gh-pages")
    group.add_argument("--prepare-with-parent", metavar="EXPECTED_PAGES_COMMIT", help="Create a local commit only")
    args = cli.parse_args()
    try:
        files = verify(Path(os.path.abspath(args.site)), args.published_checkout)
        if args.prepare_with_parent is not None:
            print(prepare(Path(__file__).resolve().parents[1], files, args.prepare_with_parent))
        else:
            print(f"Verified {len(files)} files against the reviewed academic export")
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        cli.error(str(exc))
