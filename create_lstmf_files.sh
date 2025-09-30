#!/bin/bash

# Define the input and output directories
IMAGE_DIR="tesseract_data"
OUTPUT_DIR="lstmf/lstmf_files"

# Create the output directory if it doesn't exist
mkdir -p "$OUTPUT_DIR"

# Loop through all .tif files in the images directory
for image_file in "$IMAGE_DIR"/*.tif; do
    # Get the file name without extension
    filename=$(basename -- "$image_file")
    filename_no_ext="${filename%.*}"
    
    # Run the Tesseract command for each file
    echo "Processing $image_file..."
    tesseract "$image_file" "$OUTPUT_DIR/$filename_no_ext" --psm 6 lstm.train
done

echo "All .lstmf files have been created in $OUTPUT_DIR"