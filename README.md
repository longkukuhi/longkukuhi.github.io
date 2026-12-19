# Zijun Long · Academic website

Personal academic website for Zijun Long at Hunan University. The site presents research in multimodal retrieval, robotic perception and industrial visual analysis. [Visit the website](https://longkuku.com/) · [Browse publications](https://longkuku.com/publications/)

## Edit the site

| Content                                          | Source                                                                                                                     |
| ------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------- |
| Homepage introduction and background             | [Homepage](_pages/about.md) and [About](_pages/atlas-about.html)                                                           |
| Publications and selected papers on the homepage | [BibTeX entries](_bibliography/papers.bib)                                                                                 |
| News announcements                               | [News entries](_news/)                                                                                                     |
| Homepage research figures and descriptions       | [Research projects](_data/atlas_projects.yml) and [figures](assets/research/)                                              |
| Research code and teaching                       | [Repository list](_data/repositories.yml), [descriptions](_data/atlas_repositories.yml) and [teaching](_pages/teaching.md) |
| Site identity, URL and navigation settings       | [Jekyll configuration](_config.yml) and [main navigation](_data/atlas_navigation.yml)                                      |

For a new paper, add the BibTeX entry and set `selected={true}` if it should also appear on the homepage. The theme's publication formatting and other options are documented in the [customization guide](CUSTOMIZE.md).

## Preview and check a change

With Docker and Compose installed, run these commands from the repository root.

```sh
docker compose pull
docker compose up
```

Open <http://localhost:8080> and check the affected pages. Native Ruby setup and additional options are in the [installation guide](INSTALL.md). After Jekyll builds the site into `_site/`, the repository's checker validates same-site links and media references.

```sh
python3 -m unittest discover -s tests
python3 scripts/check_site.py _site --site-url https://longkuku.com/
```

The [build workflow](.github/workflows/deploy.yml) checks Jekyll output on pushes and pull requests. It never publishes that output.

## Publish reviewed pages

Only the reviewed export belongs on `gh-pages`. The [release script](scripts/prepare_academic.py) pins ten academic pages, eleven resources, the error page, `.nojekyll`, `CNAME`, `robots.txt` and `sitemap.xml`. For a new release, review the exported files and update their exact paths, SHA-256 digests and Git tree ID on `master` first.

From an up-to-date `master` checkout, verify the approved directory outside the repository and review both branch heads.

```sh
python3 scripts/prepare_academic.py "$SITE"
git fetch --no-tags origin refs/heads/master:refs/remotes/origin/master refs/heads/gh-pages:refs/remotes/origin/gh-pages
git log -1 origin/master
git log -1 origin/gh-pages
```

Set `PARENT` to the full reviewed `origin/gh-pages` commit ID. Prepare a local commit, inspect its parent, tree and changes, and stop if either branch has moved.

```sh
CANDIDATE=$(python3 scripts/prepare_academic.py "$SITE" --prepare-with-parent "$PARENT") || exit 1
git show -s --format='%H %P %T' "$CANDIDATE"
git diff --stat "$PARENT" "$CANDIDATE"
```

Only after approval, publish with `git push origin "$CANDIDATE:refs/heads/gh-pages"`. If rejected, review the new branch head before preparing another release. Never force a push. Run [Verify published academic pages](.github/workflows/broken-links-site.yml) manually on `master` to check the deployed branch.

## Theme and credits

The site uses [al-folio](https://github.com/alshedivat/al-folio), a Jekyll theme for academics. Its original design grew from [Lia Bogoev's **\*folio**](https://github.com/bogoli/-folio). See the [MIT license](LICENSE), [theme FAQ](FAQ.md) and [contributor guide](CONTRIBUTING.md).

### Upstream al-folio maintainers

<!-- ALL-CONTRIBUTORS-LIST:START - Do not remove or modify this section -->
<!-- prettier-ignore-start -->
<!-- markdownlint-disable -->
<table>
  <tbody>
    <tr>
      <td align="center" valign="top" width="14.28%"><a href="http://maruan.alshedivat.com"><img src="https://avatars.githubusercontent.com/u/2126561?v=4" width="100px;" alt=""/><br /><sub><b>Maruan</b></sub></a></td>
      <td align="center" valign="top" width="14.28%"><a href="http://rohandebsarkar.github.io"><img src="https://avatars.githubusercontent.com/u/50144004?v=4" width="100px;" alt=""/><br /><sub><b>Rohan Deb Sarkar</b></sub></a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://amirpourmand.ir"><img src="https://avatars.githubusercontent.com/u/32064808?v=4" width="100px;" alt=""/><br /><sub><b>Amir Pourmand</b></sub></a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://george-gca.github.io/"><img src="https://avatars.githubusercontent.com/u/31376482?v=4" width="100px;" alt=""/><br /><sub><b>George</b></sub></a></td>
    </tr>
  </tbody>
</table>

<!-- markdownlint-restore -->
<!-- prettier-ignore-end -->

<!-- ALL-CONTRIBUTORS-LIST:END -->

### Upstream contributors

<a href="https://contrib.rocks">
  <img src="https://contrib.rocks/image?repo=alshedivat/al-folio" />
</a>
