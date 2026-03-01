import cv2
import numpy as np
import sys
import os

def process_sprite(path, target_color=[0, 255, 0]):
    if not os.path.exists(path):
        print(f"File not found: {path}")
        return
        
    img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if img is None:
        print(f"Could not read {path}")
        return
        
    # If already RGBA, just use RGB for keying
    if img.shape[2] == 4:
        rgb = img[:,:,:3]
        alpha = img[:,:,3]
    else:
        rgb = img
        alpha = np.ones(img.shape[:2], dtype=np.uint8) * 255

    # Target color is BGR in OpenCV
    bgr_target = np.array([target_color[2], target_color[1], target_color[0]])
    
    # Create mask for green (tolerance)
    lower_bound = np.array([0, 200, 0])
    upper_bound = np.array([100, 255, 100])
    
    mask = cv2.inRange(rgb, lower_bound, upper_bound)
    
    # Invert mask (we want to keep non-green)
    mask = cv2.bitwise_not(mask)
    
    # Apply mask to alpha channel
    res_alpha = cv2.bitwise_and(alpha, mask)
    
    # Create output image
    b, g, r = cv2.split(rgb)
    result = cv2.merge([b, g, r, res_alpha])
    
    out_path = path.replace('.png', '_transparent.png')
    cv2.imwrite(out_path, result)
    print(f"Processed {path} -> {out_path}")

sprites = [
    'assets/player_sprite.png',
    'assets/grublin_sprite.png',
    'assets/boss_sprite.png'
]

for s in sprites:
    process_sprite(s)
