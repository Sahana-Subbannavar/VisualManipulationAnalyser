# highlight.py
import os
import cv2
import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.model_selection import train_test_split


os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

EXCEL_PATH = "C:/Projects/AlterationClassifyDataset/DESCRIPTION/Dataset_description_v2.xlsx"
DATASET_DIR = "C:/Projects/AlterationClassifyDataset"

def build_fast_scnn(input_shape):
    from tensorflow.keras.layers import Conv2D, BatchNormalization, ReLU, DepthwiseConv2D, GlobalAveragePooling2D, Reshape, Multiply, Add, UpSampling2D, Input, Concatenate
    from tensorflow.keras.models import Model

    def conv_bn_relu(x, filters, kernel, strides=1):
        x = Conv2D(filters, kernel, strides=strides, padding="same", use_bias=False)(x)
        x = BatchNormalization()(x)
        return ReLU()(x)

    def depthwise_separable_conv(x, filters, strides=1):
        x = DepthwiseConv2D(kernel_size=3, strides=strides, padding='same', use_bias=False)(x)
        x = BatchNormalization()(x)
        x = ReLU()(x)
        x = Conv2D(filters, kernel_size=1, padding='same', use_bias=False)(x)
        x = BatchNormalization()(x)
        return ReLU()(x)

    inputs = Input(shape=input_shape)
    
    # Encoder Path (Downsampling)
    s1 = conv_bn_relu(inputs, 32, 3, strides=2) # 64x64
    s2 = depthwise_separable_conv(s1, 64, strides=2) # 32x32
    s3 = depthwise_separable_conv(s2, 128, strides=2) # 16x16
    s4 = depthwise_separable_conv(s3, 256, strides=2) # 8x8

    # Global Feature Extractor (Branch 1)
    x_global = GlobalAveragePooling2D()(s4)
    x_global = Reshape((1, 1, 256))(x_global)
    x_global = Conv2D(128, 1, padding='same')(x_global)
    x_global = ReLU()(x_global)
    x_global = UpSampling2D(size=(input_shape[0]//16, input_shape[1]//16), interpolation='bilinear')(x_global) # Upsample to 8x8

    # Detail Branch (Branch 2) - to capture finer details
    x_detail = conv_bn_relu(inputs, 32, 3, strides=2) # 64x64
    x_detail = conv_bn_relu(x_detail, 32, 3, strides=2) # 32x32

    # Feature Fusion (Combining Global and Detail features)
    # Resize s4 (8x8) to match x_detail (32x32)
    x_fused = UpSampling2D(size=(4, 4), interpolation='bilinear')(s4)
    x_fused = Concatenate()([x_fused, x_detail]) # Concatenate detail and global features

    # Refinement path
    x_fused = depthwise_separable_conv(x_fused, 128)
    x_fused = depthwise_separable_conv(x_fused, 64)

    # Upsampling to original size
    x = UpSampling2D(size=(2, 2), interpolation='bilinear')(x_fused) # 64x64
    x = UpSampling2D(size=(2, 2), interpolation='bilinear')(x) # 128x128
    
    outputs = Conv2D(1, (1, 1), activation="sigmoid")(x)

    model = Model(inputs, outputs)
    model.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])
    return model

def load_images_and_masks(dataset_dir, excel_path):
    df = pd.read_excel(excel_path)
    image_list = []
    mask_list = []

    for idx, row in df.iterrows():
        tampered_folder = str(row.get("TAMPERED IMAGE")).strip()
        mask_folder = str(row.get("MASK")).strip()

        if not tampered_folder or not mask_folder:
            continue

        tampered_path = os.path.join(dataset_dir, "TAMPERED", tampered_folder)
        mask_base_path = os.path.join(dataset_dir, "MASK", mask_folder)

        if not os.path.isdir(tampered_path) or not os.path.isdir(mask_base_path):
            continue

        for file in os.listdir(tampered_path):
            if not file.lower().endswith((".jpg", ".jpeg", ".png", ".bmp")):
                continue

            image_path = os.path.join(tampered_path, file)
            image = cv2.imread(image_path)
            if image is None:
                continue

            filename_no_ext = os.path.splitext(file)[0]
            matched_mask = None

            # Check mask directly in the mask folder
            for mask_candidate in os.listdir(mask_base_path):
                full_mask_path = os.path.join(mask_base_path, mask_candidate)
                if os.path.isfile(full_mask_path) and filename_no_ext.split("_")[1] in mask_candidate:
                    matched_mask = full_mask_path
                    break

            # If not found, look inside subfolders
            if matched_mask is None:
                for subfolder in os.listdir(mask_base_path):
                    subfolder_path = os.path.join(mask_base_path, subfolder)
                    if os.path.isdir(subfolder_path):
                        for mf in os.listdir(subfolder_path):
                            if filename_no_ext.split("_")[1] in mf:
                                matched_mask = os.path.join(subfolder_path, mf)
                                break
                    if matched_mask:
                        break

            if not matched_mask or not os.path.exists(matched_mask):
                continue

            mask = cv2.imread(matched_mask)
            if mask is None:
                continue

            # Convert to binary: black = tampered
            mask_resized = cv2.resize(mask, (128, 128), interpolation=cv2.INTER_NEAREST)
            binary_mask = np.all(mask_resized == [0, 0, 0], axis=-1).astype(np.float32)

            # Skip fully black masks (may be invalid)
            if np.sum(binary_mask) / (128 * 128) > 0.98:
                continue

            image_resized = cv2.resize(image, (128, 128)).astype(np.float32) / 255.0
            image_list.append(image_resized)
            mask_list.append(np.expand_dims(binary_mask, axis=-1))

    if not image_list:
        print("No valid image-mask pairs found. Please check your dataset paths and file names.")
        return np.array([]), np.array([])

    return np.array(image_list, dtype=np.float32), np.array(mask_list, dtype=np.float32)

def train_model(dataset_dir):
    gpus = tf.config.list_physical_devices('GPU')
    if gpus:
        try:
            for gpu in gpus:
                tf.config.experimental.set_memory_growth(gpu, True)
            print(f"TensorFlow detected {len(gpus)} GPU(s): {gpus}")
        except RuntimeError as e:
            print(e)
    

    images, masks = load_images_and_masks(dataset_dir, EXCEL_PATH)
    if len(images) == 0:
        print("No images loaded. Model training cannot proceed.")
        return None

    print(f"Loaded {len(images)} image-mask pairs. Splitting data into training and testing sets...")
    X_train, X_test, y_train, y_test = train_test_split(images, masks, test_size=0.2, random_state=42)
    model = build_fast_scnn((128, 128, 3))
    model.fit(X_train, y_train, epochs=50, batch_size=32, validation_data=(X_test, y_test), verbose=1)
    print("Model training complete.")
    return model

def highlight_tampered_regions(original_image, binary_mask, min_area=500, max_regions=2):
    """
    Draws bold red circles around the top tampered regions (based on area).
    """
    mask = (binary_mask > 0).astype(np.uint8)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Sort contours by area, descending
    contours = sorted(contours, key=cv2.contourArea, reverse=True)

    result = original_image.copy()
    count = 0

    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area >= min_area:
            (x, y), radius = cv2.minEnclosingCircle(cnt)
            center = (int(x), int(y))
            radius = int(radius)
            # Draw thicker and more visible red circle
            cv2.circle(result, center, radius, (0, 0, 255), thickness=4)
            count += 1
            if count >= max_regions:
                break  # Only draw up to max_regions

    return result



model = None

def generate_mask(input_image: np.ndarray, save_path: str = "output/highlighted_image.png") -> tuple[np.ndarray, np.ndarray, float]:
    global model
    if model is None:
        model = train_model(DATASET_DIR)
        if model is None:
            raise RuntimeError("Model could not be trained. Dataset may be empty or invalid.")

    original_size = (input_image.shape[1], input_image.shape[0])
    resized_image = cv2.resize(input_image, (128, 128)) / 255.0
    prediction = model.predict(np.expand_dims(resized_image, axis=0))[0, :, :, 0]

    binary_mask = (prediction > 0.6).astype(np.uint8) * 255  # Use a stricter threshold (0.6)
    binary_mask = cv2.resize(binary_mask, original_size, interpolation=cv2.INTER_NEAREST)

    contours, _ = cv2.findContours(binary_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    clean_mask = np.zeros_like(binary_mask)

    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area > 500:  # Only keep regions with area > 500 pixels
            cv2.drawContours(clean_mask, [cnt], -1, 255, -1)
    final = highlight_tampered_regions(input_image, clean_mask)

    altered_percentage = (np.sum(clean_mask == 255) / clean_mask.size) * 100

    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    cv2.imwrite(save_path, final)

    return clean_mask, final, altered_percentage

def process_tampered_image(image_input):
    global model
    if model is None:
        model = train_model(DATASET_DIR)
        if model is None:
            print("Error: Model could not be trained, cannot process image.")
            return False
    try:
        if isinstance(image_input, str):
            image = cv2.imread(image_input)
            if image is None:
                raise ValueError(f"Failed to load image from path: {image_input}")
        else:
            image = image_input
        image = cv2.resize(image, (128, 128))
        image = image.astype("float32") / 255.0
        return True
    except Exception as e:
        print("Error processing tampered image:", e)
        return False

if __name__ == "__main__":
    print("Starting manual execution: Training model...")
    model = train_model(DATASET_DIR)
    if model:
        print("Model trained successfully in manual execution.")
    else:
        print("Model training failed in manual execution.")