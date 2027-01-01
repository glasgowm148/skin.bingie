# Publishing the Kodi repository

[Installation instructions](../README.md#install) · [File Manager source](https://glasgowm148.github.io/skin.bingie/) · [Deployment history](https://github.com/glasgowm148/skin.bingie/actions/workflows/repository.yml)

## Publish a skin update

1. Run the checks on the appropriate branch. Build the ZIP and its SHA-256 file with `python3 scripts/build_skin.py`, or use the pair tested by CI.
2. Create a draft GitHub release tagged `v<version>` against the tested commit. Attach `skin.bingie-<version>.zip` and `skin.bingie-<version>.zip.sha256`. Mark betas as prereleases. Publish after both uploads finish.
3. Check **Publish Kodi repository** in Actions. Its build job uses the publisher on `main`, verifies the release assets and deploys a single Pages artifact. A failed build leaves the previous site online. To refresh manually, run that workflow on `main`. This also works for tags created before the publisher existed or releases created by another workflow with the default GitHub token.
4. In Kodi, open **Add-ons → Install from repository** and check the version in the appropriate repository. Use **Check for updates** to request a refresh. Kodi respects the user's automatic update settings and the installed add-on's origin.

| Channel | Accepted GitHub releases | Kodi API |
| --- | --- | --- |
| Omega | Highest published `v2.0.x.y` stable version | `xbmc.gui` 5.17.0 |
| Piers beta | Highest published `v2.1.x.y`, including prereleases | `xbmc.gui` 5.18.0 |

Drafts and branch builds stay out of both feeds. Versions are ordered numerically. Each feed advertises one skin version and keeps the preceding ZIP available for cached indexes. Use a new version for fixes. Replacing a ZIP in place or removing a newer release will not downgrade an installed skin.

## Check a live release

In [Validate skin](https://github.com/glasgowm148/skin.bingie/actions/workflows/validate.yml), choose **Run workflow** on `main` and enable **Live install from File Manager on Kodi 21 and 22**. Run it after Pages deploys. It uses fresh Linux profiles with just the Bingie File Manager source, follows the ZIP picker, checks dependencies and origins, activates Bingie, completes both welcome screens and verifies Home before and after a restart. It checks that the skin installs alone, cancels the first prompt, then installs both companions from Skin settings and verifies their origins, Kodi Manager sign-in and read-only defaults. It never connects to your TV. The separate render job uses a prepared profile and can use helper stubs.

## Repository builds

Kodi prefers its official versions of Studio Icons and AutoCompletion. The original Bingie manifests require newer packages from Matke, so a clean Kodi installation rejects the skin. The publisher verifies the release ZIP first, then writes a separate `+repo.1` ZIP with the minimums set to `0.0.24` and `2.1.2` respectively. The version and requirements in the index match the ZIP. No other files in the skin change.

GitHub retains the original ZIP and checksum. The repository serves the original ZIP when the manifest already uses the official minimums, as in Omega 2.0.2.21 and Piers 2.1.0.9. Its SHA-256 endpoint returns only the digest. An unfamiliar requirement fails publication for review. Change the repository revision suffix if you change the package recipe for an existing release.

## Repository previews

Kodi shows the screenshots listed in the catalogue before installation. The publisher adds two [clean-profile screenshots](https://github.com/glasgowm148/skin.bingie/actions/runs/52947730592) per channel from `repository/previews` and the generic Experience options screenshot from `docs/screenshots`. These catalogue images do not change the skin ZIP or its version. Use only disposable profiles with no household data when refreshing them.

## Update the optional companions

Both channels offer [Bingie Companion](https://github.com/glasgowm148/bingie-companion/releases) and [Kodi Manager](https://github.com/glasgowm148/kodi-manager/releases). Neither is a skin dependency. Keep existing repository IDs and do not redirect installations from another origin.

Review the published ZIPs before updating the version and SHA-256 pins in `scripts/build_repository.py`. The publisher verifies each ZIP, reads the manifest and copies the declared artwork. It checks the Manager service entry point too. Test **Skin settings → Companion setup** with a clean profile and an upgrade before pushing a builder change to `main`, since that push deploys both feeds.

The **voice/** directory carries the signed Android APK from the Companion release. Check its signature and update `VOICE_FILE` and `VOICE_SHA256` when it changes. Keep the [voice page](https://glasgowm148.github.io/skin.bingie/voice/) URL stable so the QR code in older skins keeps working. The app is installed through Android. The advanced profile coordinator remains a separate GitHub download.

## Maintain the source

- Pages uses GitHub Actions. The `github-pages` environment allows `main` and release tags matching `v2.0.*` and `v2.1.*`. Keep the publishing workflow on both release branches so tagged versions can trigger it. The builder and templates live on `main`.
- `repository/addon.xml.in` defines both installers. If installer contents change, bump its version and update the linked filenames. Ordinary skin releases only change the repository index and packages.
- Kodi selects directories by `xbmc.addon` API version. For example, Kodi 22 RC1 reports 21.90.901. Keep the two ranges separate.
- The helper index selects four dependencies from a pinned [Matke snapshot](https://github.com/matke-84/repository.bingie/tree/17b28087ea7113e9f02bd3709b0d7a92c39f8614/omega). Those ZIPs stay upstream. Each main feed carries the reviewed TMDb Bingie Helper separately. The fork's own skin and repository ZIPs use SHA-256 sidecars. All three indexes have SHA-256 checksums.
- [Kodi reads directory listings](https://github.com/xbmc/xbmc/blob/Omega/xbmc/filesystem/HTTPDirectory.cpp) without JavaScript. Keep relative links and their displayed filenames identical. Test the root ZIP and the beta folder through **Install from zip file**.

To reproduce a Pages build from the root of a clean checkout, choose a new output directory and run the commands below.

```sh
mkdir -p dist
gh api --paginate 'repos/glasgowm148/skin.bingie/releases?per_page=100' | jq -s 'add | map(select(.draft == false))' > dist/releases.json
python3 -m unittest discover -s tests -p test_repository.py
python3 scripts/build_repository.py dist/releases.json dist/site
```
