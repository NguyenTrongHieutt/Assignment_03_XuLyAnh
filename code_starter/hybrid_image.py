import numpy as np
import matplotlib.pyplot as plt
import cv2

def load_image(path):
    """Loads an image, converts to grayscale, and scales to [0,1]."""
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"Image not found: {path}")
    return img.astype(float) / 255.0

def save_image(path, img):
    """Normalizes and saves an image."""
    img = np.clip(img, 0, 1)
    img = (img * 255).astype(np.uint8)
    cv2.imwrite(path, img)

# ==========================================
# PART 1: FOURIER UTILITIES
# ==========================================

def apply_fourier(image):
    """
    1. Apply 2D FFT.
    2. Shift the zero-frequency component to the center.
    Returns: Complex 2D array.
    """
    # TODO: Implement this
    return np.fft.fftshift(np.fft.fft2(image))
    return None

def apply_inverse_fourier(freq_img):
    """
    1. Inverse shift the spectrum.
    2. Apply Inverse 2D FFT.
    3. Return the real part (np.real).
    Returns: Real 2D array.
    """
    # TODO: Implement this
    return np.real(np.fft.ifft2(np.fft.ifftshift(freq_img)))
    return None

# ==========================================
# PART 2: FILTER CONSTRUCTION
# ==========================================

def make_gaussian_filter(shape, sigma, high_pass=False):
    """
    Creates a 2D Gaussian filter.
    
    Args:
        shape: (rows, cols) of the image.
        sigma: The cutoff frequency (standard deviation).
        high_pass: If True, return 1 - Gaussian.
    
    Returns:
        2D array of floats (0.0 to 1.0).
    """
    rows, cols = shape
    # TODO:
    # 1. Create a coordinate grid (xx, yy) centered at (rows//2, cols//2).
    # 2. Calculate squared Euclidean distance: dist_sq = x^2 + y^2
    # 3. Compute Gaussian: exp(-dist_sq / (2 * sigma^2))
    # 4. If high_pass is True, return 1 - result.
    xx, yy = np.meshgrid(np.arange(cols) - cols // 2, np.arange(rows) - rows // 2)
    dist_sq = xx**2 + yy**2
    result = np.exp(-dist_sq / (2 * sigma**2))
    if high_pass:
        return 1 - result
    return result
    
    return np.zeros(shape) # Just for placeholder, you need to change this

# ==========================================
# PART 3: HYBRID COMBINATION
# ==========================================

def create_hybrid_image(img_A, img_B, sigma_A, sigma_B):
    """
    img_A: Image to be Low-Passed (The 'Far' image)
    img_B: Image to be High-Passed (The 'Near' image)
    sigma_A: Cutoff for Low-Pass
    sigma_B: Cutoff for High-Pass
    
    Returns:
        hybrid_image: The combined image in spatial domain.
        low_freq_img: The low-passed version of img_A (spatial).
        high_freq_img: The high-passed version of img_B (spatial).
    """
    
    # 1. Transform to Frequency Domain
    F_A = apply_fourier(img_A)
    F_B = apply_fourier(img_B)
    
    # 2. Generate Filters
    # TODO: Use make_gaussian_filter to create 'filter_low' and 'filter_high'
    filter_low = make_gaussian_filter(img_A.shape, sigma_A)
    filter_high = make_gaussian_filter(img_B.shape, sigma_B, high_pass=True)
    
    # 3. Apply Filters (Element-wise multiplication)
    # TODO: F_A_filtered = ...
    F_A_filtered = F_A * filter_low
    # TODO: F_B_filtered = ...
    F_B_filtered = F_B * filter_high
    
    # 4. Combine Spectra
    # TODO: F_hybrid = ...
    F_hybrid = F_A_filtered + F_B_filtered
    
    # 5. Reconstruct to Spatial Domain
    # TODO: Use apply_inverse_fourier to get the 3 return images
    hybrid_image = apply_inverse_fourier(F_hybrid)
    low_freq_img = apply_inverse_fourier(F_A_filtered)
    high_freq_img = apply_inverse_fourier(F_B_filtered)
    return hybrid_image, low_freq_img, high_freq_img
    
    return np.zeros_like(img_A), np.zeros_like(img_A), np.zeros_like(img_A) # Placeholder

# ==========================================
# MAIN EXECUTION AND VISUALIZATION
# ==========================================

if __name__ == "__main__":
    img_far = load_image('../data/part_3/low_freq.png')
    img_near = load_image('../data/part_3/high_freq.png')
    
    sigma_low = 15  # For  (Blurry)
    sigma_high = 20 # For  (Edges)

    hybrid, low_spatial, high_spatial = create_hybrid_image(img_far, img_near, sigma_low, sigma_high)

    # Save results
    save_image('figures/hybrid_result.png', hybrid)
    save_image('figures/low_pass_component.png', low_spatial)
    save_image('results/high_pass_component.png', high_spatial + 0.5)

    # Visualization code for the report
    plt.figure(figsize=(12, 6))
    
    plt.subplot(2, 3, 1)
    plt.imshow(img_far, cmap='gray')
    plt.title("Input A (Far)")
    plt.axis('off')
    
    plt.subplot(2, 3, 2)
    plt.imshow(img_near, cmap='gray')
    plt.title("Input B (Near)")
    plt.axis('off')
    
    plt.subplot(2, 3, 3)
    plt.imshow(hybrid, cmap='gray')
    plt.title(f"Hybrid Result\nLow_sigma={sigma_low}, High_sigma={sigma_high}")
    plt.axis('off')

    
    def plot_spectrum(img, title, ax_idx):
        f = np.fft.fftshift(np.fft.fft2(img))
        mag = np.log(np.abs(f) + 1)
        plt.subplot(2, 3, ax_idx)
        plt.imshow(mag, cmap='inferno')
        plt.title(title)
        plt.axis('off')

    plot_spectrum(img_far, "Spectrum A (Low Freq content)", 4)
    plot_spectrum(img_near, "Spectrum B (High Freq content)", 5)
    plot_spectrum(hybrid, "Hybrid Spectrum", 6)

    plt.tight_layout()
    plt.savefig("figures/fourier_analysis.png")
    plt.show()
    print("Processing complete. Check the 'results' folder.")
