#!/usr/bin/env python3
"""
Photo Splitter Script

Combines pairs of 4R (10×15 cm) photos into a single image with a white border
between them, ready for printing and cutting in half.
"""

import argparse
import os
from pathlib import Path
from PIL import Image, ImageDraw


# Output settings
OUTPUT_WIDTH = 6000  # Width of output image in pixels
OUTPUT_HEIGHT = 4000  # Height of output image in pixels (15x10 4R)

# Border settings - adjust this to control white border size
# This is the size of white border around the entire canvas
BORDER_SIZE = 70


def resize_photo_to_fit(photo_size: tuple, max_width: int, max_height: int) -> tuple:
    """
    Resize photo to fit within max dimensions while maintaining aspect ratio.
    
    Args:
        photo_size: Original (width, height) of the photo
        max_width: Maximum allowed width
        max_height: Maximum allowed height
    
    Returns:
        Resized (width, height) tuple
    """
    orig_width, orig_height = photo_size
    
    # Calculate scale factor to fit within max dimensions
    width_ratio = max_width / orig_width
    height_ratio = max_height / orig_height
    scale = min(width_ratio, height_ratio)
    
    # Ensure we don't scale up (only down)
    if scale > 1:
        scale = 1
    
    new_width = int(orig_width * scale)
    new_height = int(orig_height * scale)
    
    return (new_width, new_height)


def create_combined_photo(source_dir: str, result_dir: str) -> None:
    """
    Iterate through photos in source_dir, combine pairs into single images
    with a white border and crossed line between them, resized to fit 4R output.
    
    Args:
        source_dir: Directory containing source photos
        result_dir: Directory to save combined photos
    """
    source_path = Path(source_dir)
    result_path = Path(result_dir)
    
    # Create result directory if it doesn't exist
    result_path.mkdir(parents=True, exist_ok=True)
    
    # Get all JPG files sorted alphabetically
    jpg_files = sorted(source_path.glob('*.JPG'))
    
    if not jpg_files:
        print(f"No .JPG files found in {source_dir}")
        return
    
    print(f"Found {len(jpg_files)} JPG files")
    
    # Calculate available space for photos after borders
    # We need space for two photos side-by-side with a border between them
    canvas_width = OUTPUT_WIDTH
    canvas_height = OUTPUT_HEIGHT
    
    # Available width for photos (subtract border on left and right)
    available_width = canvas_width - BORDER_SIZE * 2
    # Available height for photos (subtract border on top and bottom)
    available_height = canvas_height - BORDER_SIZE * 2
    
    # Calculate maximum size for each photo (two side-by-side means width is halved)
    max_photo_width = available_width // 2
    max_photo_height = available_height
    
    # Process photos in pairs
    for i in range(0, len(jpg_files), 2):
        # Get current pair (handle odd number of photos)
        img1_path = jpg_files[i]
        img2_path = jpg_files[i + 1] if i + 1 < len(jpg_files) else None
        
        # Open first image
        img1 = Image.open(img1_path)
        
        # Handle case where we have an odd number of photos
        if img2_path is None:
            # Create a white placeholder for the second half
            img2 = Image.new('RGB', img1.size, (255, 255, 255))
        else:
            img2 = Image.open(img2_path)
        
        # Rotate photos to be vertical (portrait)
        # If landscape (width > height), rotate 90 degrees
        if img1.size[0] > img1.size[1]:
            img1 = img1.rotate(-90, expand=True)
        if img2.size[0] > img2.size[1]:
            img2 = img2.rotate(-90, expand=True)
        
        # Resize both photos to fit within available space
        resized_size = resize_photo_to_fit(img1.size, max_photo_width, max_photo_height)
        img1_resized = img1.resize(resized_size, Image.Resampling.LANCZOS)
        
        # For second image, use same width but maintain its own aspect ratio for height
        resized_size2 = resize_photo_to_fit(img2.size, max_photo_width, max_photo_height)
        img2_resized = img2.resize(resized_size2, Image.Resampling.LANCZOS)
        
        # Create canvas with white background
        combined = Image.new('RGB', (OUTPUT_WIDTH, OUTPUT_HEIGHT), (255, 255, 255))
        
        # Calculate center positions for both photos
        # Center vertically in available space
        vertical_offset = BORDER_SIZE
        img1_y = vertical_offset + (available_height - img1_resized.height) // 2
        
        # Left photo - centered vertically
        img1_x = BORDER_SIZE + (max_photo_width - img1_resized.width) // 2
        
        # Right photo - centered vertically, shifted right
        img2_x = BORDER_SIZE + max_photo_width + (max_photo_width - img2_resized.width) // 2
        img2_y = vertical_offset + (available_height - img2_resized.height) // 2
        
        # Paste resized images
        combined.paste(img1_resized, (img1_x, img1_y))
        combined.paste(img2_resized, (img2_x, img2_y))
        
        # Draw dashed line between images (vertical center of the dividing line)
        draw = ImageDraw.Draw(combined)
        
        # Line position: center of the gap between photos
        line_x = BORDER_SIZE + max_photo_width
        line_y_top = BORDER_SIZE
        line_y_bottom = BORDER_SIZE + available_height
        
        # Draw dashed line (zigzag/dashed pattern for cutting guide)
        dash_length = 20
        gap_length = 10
        
        for y in range(int(line_y_top), int(line_y_bottom), dash_length + gap_length):
            # Draw vertical dashed line
            draw.line(
                [(line_x, y), (line_x, min(y + dash_length, line_y_bottom))],
                fill='black',
                width=2
            )
        
        # Save combined image
        output_filename = f"combined_{i // 2 + 1:03d}.JPG"
        output_path = result_path / output_filename
        
        combined.save(output_path, quality=95)
        print(f"Created: {output_filename} (photos resized to {resized_size[0]}x{resized_size[1]})")
    
    print(f"\nDone! Combined photos saved to: {result_dir}")


def main():
    parser = argparse.ArgumentParser(
        description='Combine pairs of 4R photos into a single image with border and cut line.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Example usage:
  python photo-splitter.py --source ./photos --result ./output
  python photo-splitter.py -s ./photos -r ./output
        '''
    )
    
    parser.add_argument(
        '--source', '-s',
        required=True,
        help='Directory containing source photos (4R size: 10×15 cm)'
    )
    
    parser.add_argument(
        '--result', '-r',
        required=True,
        help='Directory to save combined photos'
    )
    
    args = parser.parse_args()
    
    # Validate source directory
    if not os.path.exists(args.source):
        print(f"Error: Source directory '{args.source}' does not exist.")
        return
    
    if not os.path.isdir(args.source):
        print(f"Error: '{args.source}' is not a directory.")
        return
    
    create_combined_photo(args.source, args.result)


if __name__ == '__main__':
    main()
