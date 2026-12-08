import cv2
import numpy as np
import matplotlib.pyplot as plt
import os


def get_blurred_image(img, sigma):
    """
    Applies Gaussian Blur to the image.
    Args:
        img: Grayscale input image (numpy array).
        sigma: Standard deviation for Gaussian kernel.
    Returns:
        Blurred image.
    """
    # TODO: Use cv2.GaussianBlur. 
    # Hint: Set ksize to (0,0). This tells OpenCV to automatically calculate 
    return cv2.GaussianBlur(img, (0, 0), sigmaX=sigma, sigmaY=sigma)

    raise NotImplementedError("get_blurred_image not implemented")

def compute_derivatives(img_blurred):
    """
    Computes 2nd order derivatives (Lxx, Lyy, Lxy) using Sobel.
    Args:
        img_blurred: The Gaussian smoothed image L(x,y; sigma).
    Returns:
        Lxx, Lyy, Lxy: The second derivatives (numpy arrays).
    """
    # TODO: Use cv2.Sobel.
    # Hint: Use ddepth=cv2.CV_64F to allow negative values (derivatives can be negative!).
    # Use ksize=3 for the Sobel operator.
    Lxx = cv2.Sobel(img_blurred, cv2.CV_64F, 2, 0, ksize=3)
    Lyy = cv2.Sobel(img_blurred, cv2.CV_64F, 0, 2, ksize=3)
    Lxy = cv2.Sobel(img_blurred, cv2.CV_64F, 1, 1, ksize=3)
    return Lxx, Lyy, Lxy
    raise NotImplementedError("compute_derivatives not implemented")

def compute_log_response(Lxx, Lyy, sigma):
    """
    Computes Scale-Normalized Laplacian of Gaussian (LoG) signature.
    """
    # TODO: Implement the LoG formula.
    return sigma**2 * (Lxx + Lyy)
    raise NotImplementedError("compute_log_response not implemented")

def compute_doh_response(Lxx, Lyy, Lxy, sigma):
    """
    Computes Scale-Normalized Determinant of Hessian (DoH) signature.
    """
    # TODO: Implement the DoH formula.
    return sigma**4 * (Lxx * Lyy - Lxy**2)
    raise NotImplementedError("compute_doh_response not implemented")

def visualize_blob(img_path, point, sigma_peak, output_name):
    """
    Visualizes the detected blob by drawing a circle on the image.
    The radius is approximated as r = sqrt(2) * sigma.
    """
    img_color = cv2.imread(img_path)
    if img_color is None: return
    
    x, y = point
    radius = int(np.sqrt(2) * sigma_peak)
    
    cv2.circle(img_color, (x, y), radius, (0, 0, 255), 2)
    
    cv2.drawMarker(img_color, (x,y), (0, 0, 255), cv2.MARKER_CROSS, 20, 2)
    
    if not os.path.exists('figures'): os.makedirs('figures')
    cv2.imwrite(f'figures/{output_name}', img_color)
    print(f"Saved visualization to figures/{output_name} (Radius: {radius}px)")

def analyze_scale_space(img_path):
    # 1. Load Image
    if not os.path.exists(img_path):
        print(f"Error: Image {img_path} not found.")
        return

    img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
    img = img.astype(np.float32) / 255.0

    sigmas = np.arange(2.0, 50.0, 1.0)
    
    # TODO: You must select these coordinates manually for your image!
    # Open your image in Paint/GIMP to find (x,y) pixel coordinates.
    # Format: (x, y) -> (Column, Row)
    points_of_interest = {
        'Blob Center': (687, 282), # TODO: Coordinate of a panda eye
        'Flat Region': (950, 100), # TODO: Coordinate of background
        'Strong Edge': (620, 193)  # TODO: Coordinate of a object boundary
    }
    
    # Data structure to store results
    results = {name: {'LoG': [], 'DoH': []} for name in points_of_interest}

    print("Starting Scale Sweep...")
    
    for s in sigmas:
        # -----------------------------------------------------------
        # TODO: Processing Pipeline
        # 1. Blur the image with sigma 's' (use get_blurred_image)
        # 2. Compute derivatives Lxx, Lyy, Lxy (use compute_derivatives)
        # 3. Compute normalized responses LoG and DoH for the whole image
        # -----------------------------------------------------------
        
        # blurred = ...
        # Lxx, Lyy, Lxy = ...
        blurred = get_blurred_image(img, s)
        Lxx, Lyy, Lxy = compute_derivatives(blurred)
        log_map = compute_log_response(Lxx, Lyy, s)
        doh_map = compute_doh_response(Lxx, Lyy, Lxy, s)
     
        # -----------------------------------------------------------
        # TODO: Extraction
        # For each point in points_of_interest:
        #    Extract the value at (y, x) from the response maps
        #    Use abs() to get the magnitude of the response.
        #    Append to results dictionary.
        # -----------------------------------------------------------
        for name, (x, y) in points_of_interest.items():
            results[name]['LoG'].append(abs(log_map[y, x]))
            results[name]['DoH'].append(abs(doh_map[y, x]))
        pass 

    # -----------------------------------------------------------
    # Analysis & Plotting
    # -----------------------------------------------------------
    
    # Check if we have data to plot
    if len(results['Blob Center']['LoG']) == 0:
        print("No data collected. Did you implement the loop?")
        return

    # Task A: Blob Signature Analysis
    blob_log_responses = results['Blob Center']['LoG']
    
    # TODO: Find the index of the maximum value in blob_log_responses
    # peak_idx = ...
    # peak_sigma = sigmas[peak_idx]
    
    # Placeholder:
    peak_sigma = 2.0 # should remove if you implement the blob_log_responses method
    peak_idx = int(np.argmax(blob_log_responses))
    peak_sigma = float(sigmas[peak_idx])

    print(f"Detected Peak Sigma: {peak_sigma}")
    
    visualize_blob(img_path, points_of_interest['Blob Center'], peak_sigma, 'blob_detection.png')

    # Task B: Plotting Curves
    if not os.path.exists('figures'): os.makedirs('figures')
    
    plt.figure(figsize=(10, 5))
    
    plt.subplot(1, 2, 1)
    plt.plot(sigmas, blob_log_responses, label='LoG', marker='o')
    plt.axvline(x=peak_sigma, color='r', linestyle='--', label=f'Peak: {peak_sigma}')
    plt.title(f"Blob Center Signature\nPeak Sigma: {peak_sigma}")
    plt.xlabel("Sigma")
    plt.ylabel("Response (Abs)")
    plt.grid(True)
    plt.legend()
    
    plt.subplot(1, 2, 2)
    plt.plot(sigmas, results['Strong Edge']['LoG'], label='LoG (Edge)', linestyle='--')
    plt.plot(sigmas, results['Strong Edge']['DoH'], label='DoH (Edge)')
    plt.title("Edge Response: LoG vs DoH")
    plt.xlabel("Sigma")
    plt.legend()
    plt.grid(True)
    
    plt.tight_layout()
    plt.savefig('figures/signature_plots.png')
    print("Saved plots to figures/signature_plots.png")

if __name__ == "__main__":
    analyze_scale_space('../data/part_1/panda.jpg')