# Known issues

The code is kept as it was handed in.

| Where | Input | What happens | What is right |
|---|---|---|---|
| `assignment-1-point-cloud-segmentation/segmentation-tool/readme.md` | file table | names `genai_usage.txt`, the file is `gen_ai.txt` | `gen_ai.txt` |
| `iteration_number` in `segmentation-tool/ransac.py` | a model that fits every point | stops with a `ValueError`, because `log(1 - 1)` is not defined | return 1 when `inliers == N` |
