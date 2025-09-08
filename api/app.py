# app.py
import traceback
import base64
import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
import numpy as np
from PIL import Image
import cv2
from tensorflow.keras.metrics import Precision, Recall
from sklearn.model_selection import train_test_split
from keras.models import Model
from keras.layers import Input, Conv2D, MaxPooling2D, Flatten, GlobalAveragePooling2D, Dense, Dropout,BatchNormalization
from flask import Flask, request, jsonify
from flask_cors import CORS
import gc
import tensorflow as tf
from tensorflow.keras import backend as K
from highlight import generate_mask, process_tampered_image
import time
from tensorflow.keras.optimizers import Adam  
from alterationType import predict_forgery_type
import io
K.clear_session()

dataset_path = r"C:\Projects\AlterationClassifyDataset"
original_path = os.path.join(dataset_path, "ORIGINAL")
tampered_path = os.path.join(dataset_path, "TAMPERED")

def load_images_and_labels(batch_size=64):
    images = []
    labels = []
    valid_extensions = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".gif"}
    target_shape = (32,32)  # Define the target shape for resizing

        # Load original images
    print("Loading original images...")
    for filename in sorted(os.listdir(original_path)):
        if not any(filename.lower().endswith(ext) for ext in valid_extensions):
            continue

        img = Image.open(os.path.join(original_path, filename))
        if img is not None:
            img = img.resize(target_shape)  # Resize immediately
            img_array = np.array(img, dtype=np.uint8)  # Convert to NumPy array
            if img_array.ndim == 3:  # Ensure the image has 3 channels (RGB)
                images.append(img_array)
                labels.append(0)  # Label 0 for original

            if len(images) >= batch_size:
                yield np.array(images), np.array(labels)
                images.clear()
                labels.clear()
                gc.collect()  # Free up memory

    print("Processed original images")

        # Load tampered images
    print("Loading tampered images...")
    for tampered_subfolder in sorted(os.listdir(tampered_path)):
        tampered_folder_path = os.path.join(tampered_path, tampered_subfolder)

        for filename in sorted(os.listdir(tampered_folder_path)):
            if not any(filename.lower().endswith(ext) for ext in valid_extensions):
                continue

            tampered_img = Image.open(os.path.join(tampered_folder_path, filename))
            if tampered_img is not None:
                tampered_img = tampered_img.resize(target_shape)  # Resize immediately
                tampered_array = np.array(tampered_img, dtype=np.uint8)  # Convert to NumPy array
                if tampered_array.ndim == 3:  # Ensure the image has 3 channels (RGB)
                    images.append(tampered_array)
                    labels.append(1)  # Label 1 for tampered

                # Yield a batch if the batch size is reached
            if len(images) >= batch_size:
                yield np.array(images), np.array(labels)
                images.clear()
                labels.clear()
                gc.collect()  # Free up memory

    print("Processed tampered images")

        # Yield any remaining images after the loop ends
    if len(images) > 0:
        yield np.array(images), np.array(labels)


    # Function to gather all images and labels, and split into train/test
def get_all_images_and_labels(batch_size=32):
    images = []
    labels = []

        # Collect images and labels from the generator
    for img_batch, label_batch in load_images_and_labels(batch_size):
        images.append(img_batch)
        labels.append(label_batch)

        # Concatenate all batches into one array
    images = np.concatenate(images)
    labels = np.concatenate(labels)

        # Split the dataset into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(images, labels, test_size=0.2, random_state=42)
        
    return X_train, y_train, X_test, y_test

    # Corrected part to load data
X_train, y_train, X_test, y_test = get_all_images_and_labels(batch_size=32)
X_train = X_train[:2000]
y_train = y_train[:2000]
X_test = X_test[:500]
y_test = y_test[:500]

    # Print shapes of the returned data to verify
print(f"X_train shape: {X_train.shape}")
print(f"y_train shape: {y_train.shape}")
print(f"X_test shape: {X_test.shape}")

    # Build classification model
def build_classification_model(input_shape): 
    inputs = Input(shape=input_shape)
    x = tf.keras.layers.Rescaling(1./255)(inputs)
    
    x = Conv2D(8, (3,3), activation='relu', padding='same')(x)
    x = MaxPooling2D()(x)
    x = Dropout(0.1)(x)

    x = Conv2D(16, (3,3), activation='relu', padding='same')(x)
    x = MaxPooling2D()(x)
    x = Dropout(0.2)(x)

    x = Flatten()(x)
    x = Dense(32, activation='relu')(x)
    x = Dropout(0.3)(x)

    outputs = Dense(1, activation='sigmoid')(x)

    model = Model(inputs, outputs)
    model.compile(optimizer=Adam(learning_rate=0.001),
                  loss='binary_crossentropy',
                  metrics=['accuracy', Precision(), Recall()])
    return model

    # Inference pipeline
def infer(image, model):
        # Preprocess exactly like training
    image = cv2.resize(image, (32,32))
    image = image.astype('float32') / 255.0
    image = np.expand_dims(image, axis=0)
        
    prob = model.predict(image)[0][0]
    threshold = 0.5
        
    return {
        'is_tampered': prob > threshold,
        'confidence': float(prob)  # Convert numpy float to Python float
    }
    # Flask app
app = Flask(__name__)
CORS(app, resources={
    r"/upload": {
        "origins": ["http://localhost:5173"],  # Or whatever port your React app runs on
        "methods": ["POST"],
        "allow_headers": ["Content-Type"]
    }
})
print("Flask app initialized and CORS enabled.")
    # Load data and train model once when the app starts
classification_model = build_classification_model(X_train[0].shape)  # Use the shape of the image in the dataset
classification_model.fit(X_train, y_train,validation_data=(X_test, y_test),epochs=50,batch_size=64,verbose=1)

def run_classification(numpy_image):
    # Convert BGR to RGB if needed (already handled in upload_image)
    if numpy_image.shape[-1] == 3 and numpy_image.shape[-1] != 3:  # Redundant check, can be simplified
        numpy_image = cv2.cvtColor(numpy_image, cv2.COLOR_BGR2RGB)

    # Resize to (32, 32) to match model input
    image = cv2.resize(numpy_image, (32, 32))  # Critical fix
    image = image.astype('float32') / 255.0
    image = np.expand_dims(image, axis=0)  # Shape becomes (1, 32, 32, 3)

    prob = classification_model.predict(image)[0][0]
    return {
        'is_tampered': prob > 0.5,
        'confidence': float(prob)
    }

@app.route('/upload', methods=['POST'])
def upload_image():
    print("Headers:", request.headers)
    print("Form data:", request.form)
    print("Files:", request.files)

    print("Received request at /upload or /HomePage")
    if 'image' not in request.files:
        return jsonify({'error': 'No image part in the request'}), 400

    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No selected image'}), 400

    if file:
        try:
            # Read and convert image
            image_bytes = file.read()
            pil_image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
            numpy_image = np.array(pil_image)  # This is our canonical image variable

            # Debug: Print image shape and type
            print(f"Image shape: {numpy_image.shape}, type: {numpy_image.dtype}")

            # Step 1: Classify image
            inference_result = run_classification(numpy_image)
            print("Classification Result:", inference_result)

            response = {
                'result': 'Image is original',
                'altered_percentage': 0.0,
                'classification': 'original',
                'forgery_type': None,
                'forgery_confidence': None,
                'highlighted_image': None
            }

            if inference_result['is_tampered']:
                try:
                    output_dir = os.path.join(os.path.dirname(__file__), 'output')
                    os.makedirs(output_dir, exist_ok=True)
                    output_image_path = os.path.join(output_dir, 'highlighted_image.png')

                    _, _, altered_percentage = generate_mask(numpy_image.copy(), output_image_path)
                    if altered_percentage >= 0.5:
    
                        print("Calling predict_forgery_type with numpy_image")
                        forgery_type_result = predict_forgery_type(numpy_image.copy())
                        forgery_type_result = predict_forgery_type(numpy_image.copy())
                        top_prediction = forgery_type_result[0]['predicted_class']  # top result
                        response.update({
                            'result': 'Image is tampered',
                            'classification': 'tampered',
                            'altered_percentage': altered_percentage,
                            'forgery_type': top_prediction,
                            'forgery_confidence': forgery_type_result  # full list of confidences
                        })


            # Step 4: Add highlighted image
                    if os.path.exists(output_image_path):
                        with open(output_image_path, "rb") as img_file:
                            response['highlighted_image'] = f"data:image/png;base64,{base64.b64encode(img_file.read()).decode('utf-8')}"
                    else:
            # If altered percentage is 0, treat it as original
                        print("No significant altered area found, treating as original.")
                        response.update({
                            'result': 'Image is original',
                            'altered_percentage': 0.0,
                            'classification': 'original',
                            'forgery_type': None,
                            'forgery_confidence': None,
                            'highlighted_image': None
                        })

                except Exception as e:
                    print(f"Error in tampered image processing: {str(e)}")
                    traceback.print_exc()
                    response['result'] = 'Processing error - assumed original'

            return jsonify(response)

        except Exception as e:
            print(f"General image processing error: {str(e)}")
            traceback.print_exc()
            return jsonify({'error': 'Image processing failed'}), 500
if __name__ == '__main__':
    print("Attempting to run Flask app on 0.0.0.0:5001")
    app.run(host='0.0.0.0', port=5001, debug=False)

