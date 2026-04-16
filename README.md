# ai-commit-msg

A `prepare-commit-msg` hook that drafts a Conventional Commits message from your
staged diff. Run `git commit` with nothing staged-to-say and it fills in the
message for you; you still get to edit it in your editor before it lands.

If there's no API key configured it falls back to a heuristic that guesses the
type and scope from which files changed — surprisingly fine for small commits.

## Install

```bash
pip install -e .
aicommit install      # symlinks the hook into .git/hooks
```

Now just commit:

```bash
git add -p
git commit            # message is pre-filled, editor opens for review
```

## Config

```bash
export AICOMMIT_BASE_URL=https://api.openai.com/v1
export AICOMMIT_MODEL=gpt-4o-mini
export OPENAI_API_KEY=sk-...
```

Without a key it runs in heuristic mode.

## License

MIT
