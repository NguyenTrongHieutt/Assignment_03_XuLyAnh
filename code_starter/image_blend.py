import cv2
import numpy as np
import matplotlib.pyplot as plt
import os


def generate_gaussian_pyramid(img, levels):
    """
    Creates a Gaussian pyramid of 'levels' depth.
    Args:
        img: Input image (float32, [0,1]).
        levels: Number of levels (e.g., 6).
    Returns:
        List of images [G0, G1, ..., G_n].
    """
    pyramid = [img]
    # TODO: Loop 'levels' times.
    # apply cv2.pyrDown to the last image in the list.
    for _ in range(levels):
        pyramid.append(cv2.pyrDown(pyramid[-1]))
    
    return pyramid

def generate_laplacian_pyramid(gaussian_pyramid):
    """
    Creates a Laplacian pyramid from a Gaussian pyramid.
    Returns:
        List of images [L0, L1, ..., L_n].
    """
    laplacian_pyramid = []
    num_levels = len(gaussian_pyramid)

    # TODO: Compute Laplacian levels L0 to L_{n-1}
    # Formula: Li = Gi - Upsample(G_{i+1})
    for i in range(num_levels - 1):
        h, w = gaussian_pyramid[i].shape[:2]
        expanded = cv2.pyrUp(gaussian_pyramid[i + 1], dstsize=(w, h))  # size-match to Gi
        laplacian_pyramid.append(gaussian_pyramid[i] - expanded)
    

    # TODO: The last level of Laplacian is just the last level of Gaussian
    # Ln = Gn
    laplacian_pyramid.append(gaussian_pyramid[-1])
    
    return laplacian_pyramid

def collapse_pyramid(laplacian_pyramid):
    """
    Reconstructs the image from a Laplacian pyramid.
    Args:
        laplacian_pyramid: List [L0, L1, ..., Ln].
    Returns:
        Reconstructed image (highest resolution).
    """
    # Start with the top level (coarsest)
    current_img = laplacian_pyramid[-1]

    # TODO: Loop backwards from len(pyramid)-2 down to 0
    # Formula: Gi = Li + Upsample(G_{i+1})
    for i in range(len(laplacian_pyramid) - 2, -1, -1):
        h, w = laplacian_pyramid[i].shape[:2]
        current_img = laplacian_pyramid[i] + cv2.pyrUp(current_img, dstsize=(w, h))

    return current_img

def blend_pyramids(lap_A, lap_B, mask_pyramid):
    """
    Blends two Laplacian pyramids using a Mask pyramid.
    Formula: LS_blend = Mask * LA + (1 - Mask) * LB
    """
    blended_pyramid = []
    
    # TODO: Zip together lap_A, lap_B, and mask_pyramid
    # For each level:
    #    Compute the weighted sum.
    #    Append to blended_pyramid.
    for LA, LB, GM in zip(lap_A, lap_B, mask_pyramid):
        blended_pyramid.append(GM * LA + (1 - GM) * LB)
    
    return blended_pyramid

def run_pyramid_blending():
    A = cv2.imread('apple.jpg')
    B = cv2.imread('orange.jpg')
    if A is None: A = cv2.imread('../data/part_2/apple.png')  # data is shipped as PNG in data/part_2
    if B is None: B = cv2.imread('../data/part_2/orange.png')

    A = cv2.resize(A, (512, 512)).astype(np.float32) / 255.0
    B = cv2.resize(B, (512, 512)).astype(np.float32) / 255.0

    # 2. Create Mask (Left half white, Right half black)
    mask = np.zeros_like(A, dtype=np.float32)
    mask[:, :256, :] = 1.0 # White on left

    # 3. Construct Pyramids (e.g., 6 levels)
    levels = 6
    print("Generating Gaussian Pyramids...")
    gp_A = generate_gaussian_pyramid(A, levels)
    gp_B = generate_gaussian_pyramid(B, levels)
    gp_M = generate_gaussian_pyramid(mask, levels) # Mask needs a pyramid too!

    print("Generating Laplacian Pyramids...")
    lp_A = generate_laplacian_pyramid(gp_A)
    lp_B = generate_laplacian_pyramid(gp_B)

    # 4. Blend
    print("Blending...")
    blended_pyr = blend_pyramids(lp_A, lp_B, gp_M)

    # 5. Reconstruct
    print("Collapsing Pyramid...")
    result_pyramid = collapse_pyramid(blended_pyr)
    
    # 6. Direct Blending (Comparison)
    result_direct = A * mask + B * (1 - mask)

    # 7. Visualization
    result_pyramid = np.clip(result_pyramid, 0, 1)
    result_direct = np.clip(result_direct, 0, 1)
    
    plt.figure(figsize=(12, 6))
    plt.subplot(1, 2, 1)
    plt.imshow(cv2.cvtColor(result_direct.astype('float32'), cv2.COLOR_BGR2RGB))
    plt.title("Direct Cut-and-Paste")
    plt.axis('off')
    
    plt.subplot(1, 2, 2)
    plt.imshow(cv2.cvtColor(result_pyramid.astype('float32'), cv2.COLOR_BGR2RGB))
    plt.title("Pyramid Blending")
    plt.axis('off')
    
    if not os.path.exists('figures'): os.makedirs('figures')
    plt.savefig('figures/pyramid_blend.png')
    print("Result saved to figures/pyramid_blend.png")
    plt.show()

if __name__ == "__main__":
    run_pyramid_blending()