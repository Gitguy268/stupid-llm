# Contributing

By taking part you agree to the [Code of Conduct](CODE_OF_CONDUCT.md). Report security problems privately, see [SECURITY.md](SECURITY.md).

The most useful contribution is a question that it answers correctly. Open an issue with the exact question and the answer.

1. Branch from `main`.
2. For the page: `npm ci`, `npm run vendor`, `npx playwright install chromium webkit`, then `npm test`.
3. For the data: change `make_data.py` or `topics.txt`, build it, then run `python test_data.py`.
4. Choose settings on the `dev` questions. The `test` questions are only for the final score.
