import { Link } from 'react-router-dom';
import './NavBar.css';
const NavBar = ({ username }) => {
  return (
    <nav className="navbar">
      {username && <span className="navbar-welcome-text">Welcome, {username}!</span>}
      <ul className="nav-links">
        <li><Link to="/HomePage">Home</Link></li>
        <li><Link to="/signout">Sign Out</Link></li>
      </ul>
    </nav>
  );
};

export default NavBar;
