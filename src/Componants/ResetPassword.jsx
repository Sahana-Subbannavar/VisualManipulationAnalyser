import { useState } from "react";
import "./ResetPassword.css";
import { Link } from "react-router-dom";
import axios from "axios";

const ResetPassword = () => {
    const [email, setEmail] = useState("");
    const [username, setUsername] = useState("");
    const [password, setPassword] = useState("");
    const [message, setMessage] = useState("");

    const handleSubmit = (event) => {
        event.preventDefault();
        axios
            .post("http://localhost:3002/ResetPassword", { email })
            .then((response) => {
                if (response.data.success) {
                    setUsername(response.data.username);
                    setPassword(response.data.password);
                    sendEmail();
                } else {
                    setMessage("Email not found");
                }
            })
            .catch((error) => {
                console.error(error);
                setMessage("Error: Unable to process request.");
            });
    };

    const sendEmail = () => {
        axios
            .post("http://localhost:3002/SendEmail", { email, username, password })
            .then((response) => {
                if (response.data.success) {
                    setMessage("Email sent successfully");
                } else {
                    setMessage("Failed to send email");
                }
            })
            .catch((error) => {
                console.error(error);
                setMessage("Error: Unable to send email.");
            });
    };

    return (
        <div className="body">
            <div className="card">
                <h4 className="Forgotpw">Forgot Password?</h4>
                <p>You can get your Password here</p>
                <input
                    type="email"
                    className="passInput"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="Enter your email"
                    required
                />
                <button type="submit" onClick={handleSubmit}>
                    Send My Password
                </button>
                <br />
                <p>
                    <Link to="/SignIn">Login here!</Link>
                </p>
            </div>
        </div>
    );
};

export default ResetPassword;
