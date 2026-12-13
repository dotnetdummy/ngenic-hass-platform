# Contributing to Ngenic Tune for Home Assistant

Thank you for your interest in contributing to `ngenic-hass-platform`! To keep maintenance manageable and reviews focused, please follow these guidelines before opening a pull request.

## 1. Open an Issue First

Every pull request must be linked to a GitHub issue.

- **New features, refactors, and behavioral changes**: Please open an issue first and **wait for maintainer approval** before spending time on a pull request. Unsolicited PRs for unapproved features or large refactors may be closed without review.
- **Small bug fixes and documentation updates**: You do not need to wait for approval, but please still open (or reference) an issue describing the bug or gap so the context is tracked.

Link the issue in your PR description using `Fixes #123` or `Closes #123`.

## 2. Policy on AI-Generated Pull Requests

Fully AI-generated, unsolicited "drive-by" pull requests are **not accepted** and will be closed.

If you use AI tools to help draft code:
- You are responsible for understanding every line you submit.
- You must follow the issue-first process above.
- You must test the change yourself against Home Assistant before opening the PR.

## 3. Guidelines for Pull Requests

- **Keep PRs focused**: One issue per pull request. Avoid unrelated formatting changes or drive-by refactors in untouched files.
- **Do not bump the version**: Leave `"version"` in `custom_components/ngenic/manifest.json` unchanged—version bumps are handled during releases.
- **Preserve entity `unique_id`s**: Do not change existing `unique_id` values unless explicitly agreed in the linked issue, as doing so breaks users' dashboards, automations, and energy statistics.
- **Respect API rate limits**: Ngenic nodes report every ~5 minutes and the API enforces rate limits (`429 Too Many Requests`). Avoid increasing polling frequency or removing startup staggering without discussion.
- **Keep translations updated**: If you change `custom_components/ngenic/strings.json`, also update `custom_components/ngenic/translations/en.json` (and `sv.json` if you can).
- **Test in Home Assistant**: Verify your changes against a Home Assistant instance and note your Home Assistant version and Ngenic hardware (e.g., Tune, Track, room sensors) in the PR description.

## 4. Reporting Bugs

When opening a bug report, please include:
- Home Assistant version and integration version
- Your Ngenic hardware setup
- Clear steps to reproduce
- Relevant logs from Home Assistant (with your API token redacted)

To enable debug logging for this integration, add the following to your `configuration.yaml`:

```yaml
logger:
  default: info
  logs:
    custom_components.ngenic: debug
```
