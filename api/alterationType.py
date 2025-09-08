# alterationType.py
import os
import numpy as np
import tensorflow as tf
from PIL import Image
import cv2
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from tensorflow.keras.models import Model, load_model
from tensorflow.keras.layers import Input, Conv2D, MaxPooling2D, Flatten, Dense
from tensorflow.keras.utils import to_categorical

# CPU-specific optimizations
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '1'  # Enable oneDNN optimizations
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['OMP_NUM_THREADS'] = str(os.cpu_count())  # Use all CPU cores

# Optimized constants for CPU
DATASET_PATH = r"C:\Projects\DescriptionDataset"
IMAGE_SIZE = (32, 32)  # Small size for CPU efficiency
MODEL_PATH = "forgery_type_model.h5"
LABELS_PATH = "label_classes.npy"
BATCH_SIZE = 64  # Optimal for CPU memory
EPOCHS = 50  # As requested

CLASS_MAP = {
    "AWGN Forged Images": "AWGN: additive white guassian noise forgery",
    "Blurred Forged Images": "blurred Forged Image",
    "Brightness Adjustment Forged Images": "brightness Adjustment Forged Image",
    "Color Level Reduction Forged Images": "color  Level Reduction Forged Image",
    "Contrast Adjustment Forged Images": "contrast Adjustment Forged Image",
    "Forged Images": "Forged Image",
    "JPEG Compressed Forged Images": "jpeg Compressed Forged Image"
}

def load_dataset_cpu():
    """CPU-optimized dataset loading"""
    images = []
    labels = []
    
    for folder, label in CLASS_MAP.items():
        folder_path = os.path.join(DATASET_PATH, folder)
        if not os.path.isdir(folder_path):
            continue
            
        # Load first 400 images per class (reduce if still slow)
        files = [f for f in os.listdir(folder_path)[:400] 
                if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        
        for file in files:
            try:
                # Using PIL for CPU-efficient loading
                with Image.open(os.path.join(folder_path, file)) as img:
                    img = img.convert("RGB").resize(IMAGE_SIZE)
                    images.append(np.array(img))
                    labels.append(label)
            except:
                continue
    
    return np.array(images), np.array(labels)

def build_cpu_model(input_shape, num_classes):
    """Minimal model optimized for CPU"""
    inputs = Input(shape=input_shape)
    
    x = Conv2D(16, (3,3), activation='relu')(inputs)
    x = MaxPooling2D((2,2))(x)
    
    x = Conv2D(32, (3,3), activation='relu')(x)
    x = MaxPooling2D((2,2))(x)
    
    x = Flatten()(x)
    x = Dense(64, activation='relu')(x)
    
    outputs = Dense(num_classes, activation='softmax')(x)
    
    model = Model(inputs, outputs)
    
    model.compile(
        optimizer=tf.keras.optimizers.Adam(),  # ✅ Fixed here
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    return model


def cpu_train():
    """CPU-optimized training"""
    print("Loading dataset (CPU-optimized)...")
    X, y = load_dataset_cpu()
    
    # Minimal preprocessing
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
    y_cat = to_categorical(y_encoded)
    X = X.astype('float32') / 255.0
    
    # Single split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_cat, test_size=0.2, random_state=42
    )
    
    model = build_cpu_model((*IMAGE_SIZE, 3), len(le.classes_))
    
    print("Starting CPU-optimized training...")
    history = model.fit(
        X_train, y_train,
        batch_size=BATCH_SIZE,
        epochs=EPOCHS,
        validation_data=(X_test, y_test),
        verbose=1
    )
    
    model.save(MODEL_PATH)
    np.save(LABELS_PATH, le.classes_)
    print("Training complete!")

def predict_forgery_type(image_np_array):
    """CPU-optimized prediction"""
    if not os.path.exists(MODEL_PATH):
        cpu_train()
    
    model = load_model(MODEL_PATH)
    labels = np.load(LABELS_PATH)
    
    # Minimal preprocessing
    if len(image_np_array.shape) == 2:
        image_np_array = cv2.cvtColor(image_np_array, cv2.COLOR_GRAY2RGB)
    img = cv2.resize(image_np_array, IMAGE_SIZE).astype('float32') / 255.0
    img = np.expand_dims(img, axis=0)
    
    preds = model.predict(img, verbose=0)[0]
    return [{'predicted_class': labels[i], 'confidence': float(preds[i])} 
           for i in range(len(labels))]

if __name__ == "__main__":
    cpu_train()