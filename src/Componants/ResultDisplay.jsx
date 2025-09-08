// ResultDisplay.jsx
import React from "react";
import PropTypes from "prop-types";
import { AlertTriangle, ShieldCheck, Download } from "lucide-react";
import "./ResultDisplay.css";

const ResultDisplay = ({ result, highlightedImage, alteredPercentage, forgeryType, forgeryConfidence }) => {
  const isTampered = result.toLowerCase().includes("tampered");

  // Prepare data for the overall alteration bar
  const overallAlteredValue = parseFloat(alteredPercentage || 0);
  const overallOriginalValue = 100 - overallAlteredValue;

  // Get the alteration type with highest confidence
  const alterationDetails = Array.isArray(forgeryConfidence) ? forgeryConfidence : [];
  const primaryAlteration = alterationDetails.sort((a, b) => b.confidence - a.confidence)[0];

  const handleDownload = () => {
    if (!highlightedImage) return;
    
    const link = document.createElement('a');
    link.href = highlightedImage;
    link.download = 'highlighted-tampered-regions.png';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  if (!result) return null;

  return (
    <div className="result-container"> {/* Added wrapper div */}
      <div className="result-header">
        {isTampered ? (
          <>
            <h3>Result: Image is altered!</h3>
            <AlertTriangle color="red" size={30} />
          </>
        ) : (
          <>
            <h3>Result: Image is original</h3>
            <ShieldCheck color="green" size={30} />
          </>
        )}
      </div>

      {isTampered && highlightedImage && (
        <div className="tamper-visualization">
          <div className="row-top">
            <div className="highlighted-image-container"> {/* Changed class name */}
              <img src={highlightedImage} alt="Highlighted tampered regions" />
              <button 
                className="download-button" 
                onClick={handleDownload}
                aria-label="Download highlighted image"
              >
                <Download size={20} />
              </button>
            </div>
          </div>

          <div className="row-bottom">
            <div className="metric-text">
              <div className="alteration-section">
                <div className="overall-alteration-display-horizontal">
                  <span className="metric-label">
                    <strong>Overall Alteration:</strong> {overallAlteredValue.toFixed(0)}%
                  </span>
                  <div className="bar-indicator-container horizontal-bar">
                    <div
                      className="bar-segment altered"
                      style={{ width: `${overallAlteredValue}%` }}
                    >
                      {overallAlteredValue > 0 && <span>{overallAlteredValue.toFixed(0)}%</span>}
                    </div>
                    <div
                      className="bar-segment original"
                      style={{ width: `${overallOriginalValue}%` }}
                    >
                      {overallOriginalValue > 0 && <span>{overallOriginalValue.toFixed(0)}%</span>}
                    </div>
                  </div>
                </div>

                <p className="alteration-type">
                  <strong>Alteration Type:</strong> {primaryAlteration?.predicted_class
                    ?.replace(/_/g, " ")
                    ?.toLowerCase()
                    ?.replace(/\b\w/g, (c) => c.toUpperCase())}
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

      {!isTampered && (
        <div className="original-image-message">
          <h5>No alterations detected. This image appears to be authentic.</h5>
        </div>
      )}
    </div>
  );
};

ResultDisplay.propTypes = {
  result: PropTypes.string,
  highlightedImage: PropTypes.string,
  alteredPercentage: PropTypes.oneOfType([PropTypes.string, PropTypes.number]),
  forgeryType: PropTypes.string,
  forgeryConfidence: PropTypes.array,
};

export default ResultDisplay;