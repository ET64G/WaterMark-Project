# Watermark Desktop Application

A simple desktop application for adding watermarks to images. Built with Python, Tkinter, and Pillow.

## Features

- Upload images (PNG, JPG, JPEG, GIF, BMP)
- Add text watermarks with customizable:
  - Position (Top Left, Top Right, Center, Bottom Left, Bottom Right)
  - Opacity (0-100%)
  - Size (Small, Medium, Large)
- Add logo/image watermarks with the same customization options
- Preview watermarked images before saving
- Save watermarked images in PNG or JPEG format

## Installation

1. Make sure you have Python 3.7 or higher installed

2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the application:
```bash
python watermark_app.py
```

2. Click "Select Image" to upload an image you want to watermark

3. Either:
   - Enter text in the watermark text field, OR
   - Click "Select Logo Image" to upload a logo image

4. Adjust the watermark settings:
   - Position: Choose where to place the watermark
   - Opacity: Adjust transparency (0-100%)
   - Size: Choose small, medium, or large

5. Click "Preview Watermark" to see the result

6. Click "Save Watermarked Image" to save your watermarked image

## Requirements

- Python 3.7+
- Pillow (PIL) library
- Tkinter (usually comes with Python)

## Notes

- Tkinter should be included with most Python installations
- On Linux, you may need to install tkinter separately: `sudo apt-get install python3-tk`
- The application supports common image formats for both input and output

