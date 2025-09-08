//authRoutes.js
import express from 'express';
import jwt from 'jsonwebtoken';
import bcrypt from 'bcryptjs';
import User from '../models/User.js';
const router = express.Router();
router.post('/Signup', async (req, res) => {
  try {
    const { username, email, password } = req.body;
    const existingUser = await User.findOne({ email });
    if (existingUser) {
      return res.status(400).json({ error: 'User already exists' });
    }
    const hashedPassword = await bcrypt.hash(password, 10);
    const user = new User({
      username,
      email,
      password: hashedPassword
    });
    await user.save();
    const token = jwt.sign(
      { userId: user._id },
      process.env.JWT_SECRET || 'sahanasubbannavar26022001',
      { expiresIn: '1h' }
    );
    res.status(201).json({ token, userId: user._id });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});
router.post('/SignIn', async (req, res) => {
  try {
    const { username, password } = req.body;

    // 1. Find the user by username
    const user = await User.findOne({ username }); // Find user by username

    // 2. Check if user exists
    if (!user) {
      return res.status(404).json({ error: 'User not found' }); // User not found error
    }

    // 3. Compare provided password with hashed password in database
    const isMatch = await bcrypt.compare(password, user.password);

    if (!isMatch) {
      return res.status(401).json({ error: 'Incorrect password' }); // Incorrect password error
    }

    // 4. If credentials are correct, generate a JWT token
    const token = jwt.sign(
      { userId: user._id },
      process.env.JWT_SECRET || 'sahanasubbannavar26022001',
      { expiresIn: '1h' }
    );

    res.status(200).json({ token, userId: user._id, username: user.username }); // Login successful
  } catch (error) {
    res.status(500).json({ error: error.message }); // Server error
  }
});
export default router;