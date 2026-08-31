# Prepare a reconstruction run

For a reproducible i2i/t2i run, use `scripts/prepare_reconstruction.py` after the reference image has been analyzed and its reconstruction spec has been written.

The command:

1. lints the specification;
2. compiles the prompt package for the target profile/adapter;
3. writes `prompt-package.json` and `reconstruction-session.json` into one output directory;
4. does **not** send an image, start ComfyUI, or generate anything.

It rejects lint warnings by default. Use `--allow-warnings` only after reviewing them deliberately. Example:

```powershell
python scripts/prepare_reconstruction.py `
  --spec reconstruction-spec.json `
  --reference reference.png `
  --adapter model-adapter.json `
  --output-dir experiments/run-001
```

After the user approves generation, use the package and session with the selected model adapter. Add each reviewed candidate through `scripts/update_reconstruction_session.py`.
