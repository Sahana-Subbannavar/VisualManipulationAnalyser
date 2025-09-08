
import { BrowserRouter, Route, Routes } from 'react-router-dom';
import SignIn from './Componants/SignIn';
import SignUp from './Componants/SignUp';
import ResetPassword from './Componants/ResetPassword';
import HomePage from './Componants/HomePage';
import SignOutPage from './Componants/SignOut';



const App = () => {
    return (
        <BrowserRouter>
            <Routes>
                <Route path="/" element={<SignIn />} />
                <Route path="/SignIn" element={<SignIn />} />
                <Route path="/SignUp" element={<SignUp />} />
                <Route path="/ResetPassword" element={<ResetPassword />} />
                <Route path="/HomePage" element={<HomePage />} />
                <Route path="/signout" element={<SignOutPage />} />
            </Routes>

        </BrowserRouter>
    );
};
export default App;
