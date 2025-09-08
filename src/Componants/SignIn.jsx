//signIn.jsx
import React from 'react';
import  { useState } from 'react';
import { Link } from 'react-router-dom';
import { useNavigate } from 'react-router-dom';
import './SignInStyle.css'; 
// import NavBar from './NavBar';
import axios from 'axios';

const SignIn = () => {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    
    const navigate = useNavigate();

    const handleSubmit = (event) => {
    event.preventDefault();

    if (username.trim() === '' || password.trim() === '') {
        alert('Please enter both username and password.');
        return;
    }

    axios.post('http://localhost:5000/api/auth/SignIn', { username, password }) // Changed port to 5000
        .then((response) => {
            console.log('Login successful:', response.data);
            localStorage.setItem('username', username);
            navigate('/HomePage');
        })
        .catch((error) => {
            if (error.response && error.response.status === 401) {
                alert('Incorrect password. Please try again.');
            } else if (error.response && error.response.status === 404) {
                alert('User not found. Please check your username.');
            } else {
                console.error('Error during login:', error);
                alert('An error occurred. Please try again later.');
            }
        });
    };

    return (
        <>
        <div className="login-container">
            <p>Already have an account?</p>
            <h3 style={{color:'black'}}>Login</h3>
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
                    type="password"
                    id="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Enter your Password"
                    required
                />
               
                    <button type="submit" onClick={handleSubmit}>Login</button>
            </form>
            <p> <Link to="/ResetPassword">Forgot password?</Link> </p>
            <br />
            <p>Not registered? <Link to="/SignUp" >Create a new account</Link></p>
        </div>
        </>
    );
};

export default SignIn;