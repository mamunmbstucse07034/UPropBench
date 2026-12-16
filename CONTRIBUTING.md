# Contributing to UPropBench

Open a GitHub issue for a bug or proposed change. Include the
UPropBench version, Python version, and a small example that
reproduces the issue. For changes that affect scores, explain the
expected behavior and which benchmark versions are affected.

From the repository root, install the package and run the checks:

```bash
python -m pip install .
upropbench --selftest
python verify.py
python verify_extensions.py
```

Submit changes as a pull request. Describe the change, the checks
you ran, and any impact on existing results. Changes to released
task sets should be proposed as a new version with new checksums.

See [GOVERNANCE.md](GOVERNANCE.md) for release and maintenance
practices, [LICENSE](LICENSE) for software, and
[LICENSE-DATA.md](LICENSE-DATA.md) for task sets and prompt text.
