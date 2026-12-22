# Photo Splitter

Combine pairs of 4R (10×15 cm) photos into a single 6000×4000 pixel image, ready for printing and cutting in half.

## Installation

```bash
pip install pillow
```

## Usage

```bash
python photo-splitter.py -s ./photos -r ./output
```

### Arguments

- `-s, --source` - Directory containing source photos (.JPG)
- `-r, --result` - Directory to save combined output images

## How It Works

- Photos are automatically rotated to vertical (portrait) orientation
- Two photos are placed side-by-side on a 6000×4000 canvas
- A dashed line marks where to cut
- White borders ensure equal spacing on left and right after cutting

## Output

Combined images are saved as `combined_001.JPG`, `combined_002.JPG`, etc.
