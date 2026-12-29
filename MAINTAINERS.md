# Maintainers

[@trythinking0](https://github.com/trythinking0) is the Core and Primary Maintainer. They triage issues, decide scope, approve merges and publish releases.

## Contributors & Automated Maintainers

| Contributor | Responsibility |
| --- | --- |
| OpenAI Codex (`@codex`) | Assisted with implementation, documentation and tests. Can draft triage notes, reproduce bugs and suggest PR fixes under human supervision. |
| GitHub Actions | Runs [CI](.github/workflows/ci.yml) for pushes and pull requests with read-only repository access. |

After enabling Codex review for this repository, comment `@codex review` on a PR. Include the failing steps and expected behavior in the PR description. Check all suggestions against the diff and local tests. The primary maintainer owns approval and release decisions.

## Release checklist

1. Confirm the package version and date the changelog entry.
2. Run a clean install, lint and tests. Inspect both themes offline.
3. Tag the reviewed commit, publish the matching GitHub release and attach the built HTML.
4. Download the attachment and check it opens offline.
