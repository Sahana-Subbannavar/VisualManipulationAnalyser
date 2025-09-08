//index.js
import express from "express";
import cors from "cors";
import dotenv from "dotenv";
import connectDB from "./config/db.js";
import authRoutes from "./routes/authRoutes.js";

dotenv.config();
const app = express();
const PORT = process.env.PORT || 5000;
// app.use(cors({
//   origin: 'http://localhost:5173', // Your React port
//   methods: ['GET', 'POST', 'OPTIONS'], // Add OPTIONS
//   allowedHeaders: ['Content-Type', 'Authorization'],
//   credentials: true
// }));

app.use((req, res, next) => {
  res.header('Access-Control-Allow-Origin', 'http://localhost:5173');
  res.header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
  res.header('Access-Control-Allow-Headers', 'Content-Type, Authorization');
  res.header('Access-Control-Allow-Credentials', 'true');
  
  if (req.method === 'OPTIONS') {
    return res.sendStatus(204);
  }
  next();
});
app.use(express.json());
connectDB();
app.options('/api/auth/SignUp', (req, res) => {
  res.header('Access-Control-Allow-Methods', 'POST, OPTIONS'); // Add OPTIONS
  res.header('Access-Control-Allow-Headers', 'Content-Type, Authorization');
  res.status(204).end();
});
app.use("/api/auth", authRoutes);
app.get("/", (req, res) => {
  res.send("🚀 Server is running!");
});
app.listen(PORT, () => {
  console.log(`✅ Server is running on http://localhost:${PORT}`);
});
