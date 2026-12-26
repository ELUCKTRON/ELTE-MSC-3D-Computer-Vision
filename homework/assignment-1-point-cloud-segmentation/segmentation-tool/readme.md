# Point Cloud Segmentation: one sphere + planes

Reads a `.pcd` file, finds one sphere and any number of planes with RANSAC (NumPy + OpenCV only), and writes a coloured ASCII `.ply`: sphere yellow, each plane its own colour, the rest grey.

## Install

Requires Python 3.9+.

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python main.py <input_file.pcd> <output_file.ply>
```

Example:

```bash
python main.py Frame7735.pcd out.ply
```

The program runs without user input. Open the result in CloudCompare or MeshLab.

## Files

| File | Content |
|---|---|
| `main.py` | command line, threshold estimation, plane and sphere extraction, colouring |
| `ransac.py` | plane and sphere models, least-squares fits, RANSAC loops |
| `my_io.py` | PCD reader (ASCII, x y z only) and PLY writer |
| `genai_usage.txt` | GenAI usage |