import { useState } from "react";
import axios from "axios";
import "./App.css";

function App() {
  const [image, setImage] = useState(null);
  const [preview, setPreview] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleImage = (e) => {
    const file = e.target.files[0];

    if (!file) return;

    setImage(file);
    setPreview(URL.createObjectURL(file));
    setResult(null);
  };

  const uploadImage = async () => {
    if (!image) {
      alert("Please select an image.");
      return;
    }

    const formData = new FormData();
    formData.append("file", image);

    try {
      setLoading(true);

      const response = await axios.post(
        "http://127.0.0.1:8000/upload",
        formData,
        {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        }
      );

      console.log(response.data);
      setResult(response.data);
    } catch (error) {
      console.error(error);
      alert("Upload Failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">

      <h1>VisionX AI</h1>

      <p className="subtitle">
        Azure Vision | Face Detection | Brand Detection
      </p>

      <input
        type="file"
        accept="image/*"
        onChange={handleImage}
      />

      {preview && (
        <img
          src={preview}
          alt="Preview"
          className="preview"
        />
      )}

      <button onClick={uploadImage}>
        Analyze Image
      </button>

      {loading && (
        <h2 className="loading">
          Analyzing...
        </h2>
      )}

      {result && (

        <div className="result">

          {/* Face Count */}

          <div className="card">

            <h2>👤 Face Detection</h2>

            <p>
              <strong>Total Faces :</strong> {result.face_count}
            </p>

          </div>

          {/* Tags */}

          <div className="card">

            <h2>🏷 Tags</h2>

            {result.tags?.length > 0 ? (

              <div className="tags">

                {result.tags.map((tag, index) => (

                  <span
                    className="tag"
                    key={index}
                  >
                    {typeof tag === "object"
                      ? tag.name
                      : tag}
                  </span>

                ))}

              </div>

            ) : (

              <p>No tags detected.</p>

            )}

          </div>

          {/* Objects */}

          <div className="card">

            <h2>📦 Objects</h2>

            {result.objects?.length > 0 ? (

              <div className="tags">

                {result.objects.map((obj, index) => (

                  <span
                    className="tag"
                    key={index}
                  >
                    {typeof obj === "object"
                      ? obj.name
                      : obj}
                  </span>

                ))}

              </div>

            ) : (

              <p>No objects detected.</p>

            )}

          </div>

          {/* OCR */}

          <div className="card">

            <h2>📄 Extracted Text</h2>

            {result.text?.length > 0 ? (

              result.text.map((line, index) => (

                <p key={index}>
                  {line}
                </p>

              ))

            ) : (

              <p>No text detected.</p>

            )}

          </div>

          {/* Brand */}

          <div className="card">

            <h2>🏷 Brand Detection</h2>

            {result.brands?.length > 0 ? (

              result.brands.map((brand, index) => (

                <p key={index}>
                  {brand.name || JSON.stringify(brand)}
                </p>

              ))

            ) : (

              <p>No brands detected.</p>

            )}

          </div>

          {/* Face Details */}

          <div className="card">

            <h2>🙂 Face Details</h2>

            {result.faces?.length > 0 ? (

              result.faces.map((face, index) => (

                <div
                  className="face-card"
                  key={index}
                >

                  <h4>Face {index + 1}</h4>

                  <p>
                    <strong>Top:</strong>{" "}
                    {face.rectangle.top}
                  </p>

                  <p>
                    <strong>Left:</strong>{" "}
                    {face.rectangle.left}
                  </p>

                  <p>
                    <strong>Width:</strong>{" "}
                    {face.rectangle.width}
                  </p>

                  <p>
                    <strong>Height:</strong>{" "}
                    {face.rectangle.height}
                  </p>

                </div>

              ))

            ) : (

              <p>No face details found.</p>

            )}

          </div>

        </div>

      )}

    </div>
  );
}

export default App;