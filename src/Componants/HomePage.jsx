// HomePage.jsx
import React, { useState, useEffect } from "react";
import axios from "axios";
import "./HomePage.css"; // Ensure this CSS file is correctly imported
import PropTypes from "prop-types";
import NavBar from "./NavBar";
import ResultDisplay from "./ResultDisplay";

const HomePage = () => {
    const [result, setResult] = useState("");
    const [error, setError] = useState("");
    const [username, setUsername] = useState("");
    const [highlightedImage, setHighlightedImage] = useState("");
    const [imagePreview, setImagePreview] = useState(null); // Keep this state here
    const [loading, setLoading] = useState(false);
    const [classification, setClassification] = useState("");
    const [alteredPercentage, setAlteredPercentage] = useState("");
    const [forgeryType, setForgeryType] = useState("");
    const [forgeryConfidence, setForgeryConfidence] = useState([]); // Initialize as an empty array

    useEffect(() => {
        const storedUsername = localStorage.getItem("username");
        if (storedUsername) {
            setUsername(storedUsername);
        }
    }, []);
    useEffect(() => {
    // Remove background image on HomePage
    const originalBackground = document.body.style.backgroundImage;
    const originalColor = document.body.style.backgroundColor;

    document.body.style.backgroundImage = "none";
    document.body.style.backgroundColor = "#f5f5f5";

    // Restore original styles when component unmounts
    return () => {
        document.body.style.backgroundImage = originalBackground;
        document.body.style.backgroundColor = originalColor;
    };
    }, []);
    const handleUpload = async (selectedFile) => {
        if (!selectedFile) {
            setError("Please select a file to upload.");
            return;
        }

        setLoading(true);
        const formData = new FormData();
        formData.append("image", selectedFile);

        try {
            const response = await axios.post('http://localhost:5001/upload', formData, {
                headers: {
                    'Content-Type': 'multipart/form-data',
                },
            })
            
            console.log("Flask Backend response:", response.data);

            if (response.data.error) {
                setError(response.data.error);
                setResult("");
                setHighlightedImage("");
                setClassification("");
                setAlteredPercentage("");
                setForgeryType("");
                setForgeryConfidence([]); // Clear state
            } else {
                if (response.data) {
                    setResult(response.data.result);
                    setForgeryType(response.data.forgery_type || "");
                    setForgeryConfidence(response.data.forgery_confidence || []); // Set forgery_confidence from backend
                    setAlteredPercentage(response.data.altered_percentage || "0");

                    if (response.data.highlighted_image) {
                        const imgData = response.data.highlighted_image.startsWith('data:')
                            ? response.data.highlighted_image
                            : `data:image/png;base64,${response.data.highlighted_image}`;
                        setHighlightedImage(imgData);
                    } else {
                         setHighlightedImage(""); // Clear if no highlighted image
                    }

                    const classificationResult = response.data.result.toLowerCase().includes('tampered')
                        ? "Tampered"
                        : "Original";
                    setClassification(classificationResult);
                }

                setError("");
            }
        } catch (error) {
            console.error("Error during upload:", error);
            if (error.response) {
                setError(`Error from server: ${error.response.data.error || error.response.statusText}`);
            } else if (error.request) {
                setError("No response from server. Is the Flask backend running?");
            } else {
                setError("An unknown error occurred while processing the image.");
            }
            setResult("");
            setHighlightedImage("");
            setClassification("");
            setAlteredPercentage("");
            setForgeryType("");
            setForgeryConfidence([]); // Clear state
        } finally {
            setLoading(false);
        }
    };

    const handleFileChange = (file) => { // Modified to accept file directly
        if (file) {
            setImagePreview(URL.createObjectURL(file));
        } else {
            setImagePreview(null);
        }
    };

    return (
        <div>
            <NavBar username={username}/>
            <div className="upload-container" style={{ flex: '0 0 auto' }}>
            <FileUpload
            handleUpload={handleUpload}
            handleFileChange={handleFileChange}
            loading={loading}
            imagePreview={imagePreview}
            />
        </div>

        {error && <div className="error">{error}</div>}

        <div className="result-content" style={{ flex: '1' }}>
            <ResultDisplay
            result={result}
            highlightedImage={highlightedImage}
            alteredPercentage={alteredPercentage}
            forgeryType={forgeryType}
            forgeryConfidence={forgeryConfidence} // Pass the new prop here
          />
        </div>
    </div>
    );};

const FileUpload = ({ handleUpload, handleFileChange, loading, imagePreview }) => {
    const [selectedFile, setSelectedFile] = useState(null);
    const [isDragOver, setIsDragOver] = useState(false);

    const handleSelection = (event) => {
        const file = event.target.files[0];
        setSelectedFile(file);
        handleFileChange(file); // Pass the file directly
    };

    const handleDrop = (event) => {
        event.preventDefault();
        setIsDragOver(false);
        const file = event.dataTransfer.files[0];
        setSelectedFile(file);
        handleFileChange(file); // Pass the file directly
    };

    const handleDragOver = (event) => {
        event.preventDefault();
        setIsDragOver(true);
    };

    const handleDragLeave = () => {
        setIsDragOver(false);
    };

    // Function to trigger file input click
    const triggerFileInput = () => {
        document.getElementById('file-upload-input').click();
    };

    return (
        <div className="upload-section">
            <div
                className={`drop-area ${isDragOver ? 'drag-over' : ''}`}
                onDrop={handleDrop}
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onClick={triggerFileInput} // Make the entire drop-area clickable
            >
                {/* Hidden file input, always present */}
                <input
                    type="file"
                    accept="image/jpeg, image/png, image/tiff"
                    onChange={handleSelection}
                    style={{ display: 'none' }}
                    id="file-upload-input"
                />

                {/* Content of the drop area */}
                <div className="drop-area-inner-content"> {/* This new div manages content layout */}
                    {/* Always show the text and button first */}
                    <p className="drag-drop-text">Drag and drop an image here</p>
                    <p className="supported-formats">Supported formats: JPG, PNG, TIFF</p>
                    <button
                        className="browse-button"
                        onClick={triggerFileInput}
                        disabled={loading}
                    >
                        Browse Files
                    </button>

                    {imagePreview && (
                        <figure className="uploaded-preview-box">
                            <img className="preview-image-in-box" src={imagePreview} alt="Uploaded" />
                        </figure>
                    )}
                </div>
            </div>
            {/* The actual upload button remains outside the drop area */}
            <button
                className="upload-button"
                onClick={() => handleUpload(selectedFile)}
                disabled={!selectedFile || loading}
            >
                {loading ? "Uploading..." : "Upload Image"}
            </button>
        </div>
    );
};

FileUpload.propTypes = {
    handleUpload: PropTypes.func.isRequired,
    handleFileChange: PropTypes.func.isRequired,
    loading: PropTypes.bool.isRequired,
    imagePreview: PropTypes.string, // Add propType for imagePreview
};

export default HomePage;