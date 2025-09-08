import { useEffect } from 'react';
import { useNavigate} from 'react-router-dom';

const SignOutPage = () => {
    const navigate = useNavigate();

    useEffect(() => {
        // Simulate sign-out process
        localStorage.removeItem('username'); // Clear any user data
        setTimeout(() => {
            navigate('/SignIn'); 
        }, 1000);
    }, [navigate]);

    return (
        <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
            <h1>Signing you out...</h1>
        </div>
    );
};

export default SignOutPage;
