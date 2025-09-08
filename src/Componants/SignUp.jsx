
//signUp.jsx
import React from 'react';
import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import './SignUpStyle.css'; 
import axios from 'axios';
import NavBar from './NavBar';

const SignUp = () => {
    const navigate = useNavigate();
    const [username, setUsername] = useState('');
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [confirmPassword, setConfirmPassword] = useState('');

    const handleSubmit = (event) => {
        event.preventDefault();
        if (password !== confirmPassword) {
            alert("Passwords do not match!");
            return;
        }
        axios.post('http://localhost:5000/api/auth/SignUp',{username, email, password})
        .then((response) => {
            console.log(response.data);
            navigate('/HomePage');
        })
        .catch((error) => {
            console.error(error);
        });
    };

    return (
        <div className="signup-container">
            <h3 style={{color:'black'}}>create account</h3>
            <form onSubmit={handleSubmit}>
                <input
                    type="text"
                    id="username"
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    placeholder="Enter your Username"
                    required
                />
                <input
                    type="email"
                    id="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="Enter your Email"
                    required
                />
                <input
                    type="password"
                    id="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Enter your Password"
                    required
                />
                <input
                    type="password"
                    id="confirmPassword"
                    value={confirmPassword}
                    onChange={(e) => setConfirmPassword(e.target.value)}
                    placeholder="Confirm your Password"
                    required
                />
                <button type="submit">Sign Up</button>
            </form>
            <br />
            <p>Already have an account? <Link to="/SignIn">Sign In</Link></p>
        </div>
    );
};
export default SignUp;

